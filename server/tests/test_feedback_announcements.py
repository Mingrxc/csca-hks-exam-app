from datetime import date, datetime, timedelta, timezone
import importlib.util
from pathlib import Path

from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi.testclient import TestClient
from pydantic import ValidationError
import pytest
from sqlalchemy import create_engine, inspect, text

from src.app import create_app
from src.common.auth import create_token
from src.common.exceptions import AppException
from src.common.time import study_day_utc_bounds, utc_now_naive
from src.config.database import get_db
from src.config.settings import settings
from src.modules.content import service as content_service
from src.modules.content.models import ContentItem
from src.modules.content.schemas import ContentItemCreate, ContentItemUpdate
from src.modules.feedback import service
from src.modules.feedback.models import Feedback
from src.modules.feedback.schemas import FeedbackCreate
from src.modules.user.models import User


@pytest.fixture
def support_client(db_session, monkeypatch):
    monkeypatch.setattr(settings, "AUTH_ALLOW_DEV_OPENID", True)
    monkeypatch.setattr(settings, "CONTENT_ADMIN_OPENIDS", "owner,dev-openid")
    monkeypatch.setattr(settings, "JWT_SECRET_KEY", "offline-tests-only-secret-with-32-characters")
    db_session.add_all([User(openid="learner"), User(openid="other")])
    db_session.commit()
    owner = User(openid="owner")
    db_session.add(owner)
    db_session.flush()
    from src.modules.admin.models import AdminOwner
    db_session.add(AdminOwner(id=1, user_id=owner.id))
    db_session.commit()
    app = create_app()

    def override_db():
        try:
            yield db_session
        except Exception:
            db_session.rollback()
            raise

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as client:
        yield client


def auth(openid="learner"):
    return {"Authorization": f"Bearer {create_token(openid)}"}


def test_announcement_popup_requires_login_and_records_display_without_a_button_click(support_client, db_session):
    from src.modules.content.models import AnnouncementDisplay

    now = utc_now_naive()
    old = ContentItem(category="notice", title="旧公告", summary="旧", body="旧", release_version="1.6.2", is_active=1, published_at=now)
    current = ContentItem(category="notice", title="本次公告", summary="更新", body="更新正文", release_version="1.6.3", is_active=1, published_at=now)
    draft = ContentItem(category="notice", title="草稿", summary="草稿", body="草稿", release_version="1.7.0", is_active=0)
    future = ContentItem(category="notice", title="定时", summary="定时", body="定时", release_version="1.7.0", is_active=1, published_at=now + timedelta(days=1))
    db_session.add_all([old, current, draft, future])
    db_session.commit()
    client = support_client
    pending_url = "/api/v1/content/announcements/pending"
    display_url = f"/api/v1/content/announcements/{current.id}/displayed"
    assert client.get(pending_url).status_code == 401
    assert client.post(display_url).status_code == 401
    assert client.get(pending_url, headers=auth()).json()["data"]["id"] == current.id
    assert db_session.query(AnnouncementDisplay).count() == 0
    assert client.post(display_url, headers=auth()).json()["data"]["displayed"] is True
    assert client.post(display_url, headers=auth()).status_code == 200
    assert db_session.query(AnnouncementDisplay).count() == 1
    assert client.get(pending_url, headers=auth()).json()["data"] is None
    assert client.get(pending_url, headers=auth("other")).json()["data"]["id"] == current.id
    assert client.post(f"/api/v1/content/announcements/{draft.id}/displayed", headers=auth()).status_code == 404
    assert client.post(f"/api/v1/content/announcements/{old.id}/displayed", headers=auth()).status_code == 404
    current.body = "编辑已展示公告也不重复提醒"
    db_session.commit()
    assert client.get(pending_url, headers=auth()).json()["data"] is None
    new = ContentItem(category="notice", title="下一次", summary="下一次", body="新公告", release_version="1.10.0", is_active=1, published_at=now)
    db_session.add(new)
    db_session.commit()
    assert client.get(pending_url, headers=auth()).json()["data"]["id"] == new.id


def feedback_payload(**overrides):
    return {"request_id": "feedback-test-001", "category": "bug", "content": "听力播放出现了问题，请帮忙检查。", "app_version": "1.5.1", **overrides}


def test_feedback_is_private_and_admin_access_requires_a_real_token(support_client, db_session):
    client = support_client
    assert client.post("/api/v1/feedback", json=feedback_payload()).status_code == 401
    assert client.get("/api/v1/feedback/admin").status_code == 401
    assert client.get("/api/v1/content/list").status_code == 401
    created = client.post("/api/v1/feedback", json=feedback_payload(), headers=auth())
    assert created.status_code == 200
    receipt = created.json()["data"]
    assert set(receipt) == {"id", "status", "created_at"}
    assert client.get("/api/v1/feedback/admin", headers=auth()).status_code == 403
    assert client.get("/api/v1/feedback/admin", headers=auth("another-user")).status_code == 401
    assert client.put(f"/api/v1/feedback/admin/{receipt['id']}/status", json={"status": "resolved"}, headers=auth()).status_code == 403
    listed = client.get("/api/v1/feedback/admin", headers=auth("owner")).json()["data"]
    assert listed["total"] == 1
    assert listed["items"][0]["content"] == feedback_payload()["content"]
    updated = client.put(f"/api/v1/feedback/admin/{receipt['id']}/status", json={"status": "read"}, headers=auth("owner"))
    assert updated.status_code == 200
    assert updated.json()["data"]["status"] == "read"
    assert client.get("/api/v1/feedback/admin?status=unread", headers=auth("owner")).json()["data"]["total"] == 0
    assert db_session.query(Feedback).count() == 1


def test_feedback_retries_are_idempotent_and_do_not_consume_frequency_quota(support_client, db_session):
    client = support_client
    first = client.post("/api/v1/feedback", json=feedback_payload(), headers=auth())
    again = client.post("/api/v1/feedback", json=feedback_payload(), headers=auth())
    assert first.json()["data"] == again.json()["data"]
    assert db_session.query(Feedback).count() == 1
    changed = client.post("/api/v1/feedback", json=feedback_payload(content="不同内容"), headers=auth())
    assert changed.status_code == 409
    frequent = client.post("/api/v1/feedback", json=feedback_payload(request_id="feedback-test-002"), headers=auth())
    assert frequent.status_code == 429
    other = client.post("/api/v1/feedback", json=feedback_payload(), headers=auth("other"))
    assert other.status_code == 200


def test_feedback_rejects_stale_tokens_without_creating_an_account(support_client, db_session):
    response = support_client.post("/api/v1/feedback", json=feedback_payload(), headers=auth("deleted-user"))
    assert response.status_code == 401
    assert db_session.query(User).filter_by(openid="deleted-user").count() == 0


@pytest.mark.parametrize("change", [{"content": "  \n "}, {"content": "字" * 1001}, {"category": "invalid"}, {"user_id": 999}, {"request_id": "bad"}])
def test_feedback_validates_text_type_and_owner_cannot_be_spoofed(support_client, change):
    response = support_client.post("/api/v1/feedback", json=feedback_payload(**change), headers=auth())
    assert response.status_code == 422


def test_feedback_daily_limit_uses_the_beijing_day(db_session, monkeypatch):
    now = datetime(2026, 10, 25, 12)
    bounds = study_day_utc_bounds(date(2026, 10, 25))
    monkeypatch.setattr(service, "utc_now_naive", lambda: now)
    monkeypatch.setattr(service, "study_day_utc_bounds", lambda: bounds)
    user = User(openid="daily-feedback-user")
    db_session.add(user)
    db_session.flush()
    for index in range(20):
        db_session.add(Feedback(user_id=user.id, request_id=f"daily-{index:04}", category="other", content="意见", app_version="1.5.1", created_at=now - timedelta(minutes=5)))
    db_session.commit()
    with pytest.raises(AppException) as error:
        service.submit_feedback(db_session, user.id, FeedbackCreate(**feedback_payload()))
    assert error.value.code == 42962


def make_content(db_session, **overrides):
    item = ContentItem(category="notice", title="版本更新", summary="更新摘要", body="第一项\n第二项",
                       release_version="1.5.1", is_active=1,
                       published_at=utc_now_naive() - timedelta(days=1))
    for name, value in overrides.items():
        setattr(item, name, value)
    db_session.add(item)
    db_session.commit()
    return item


def test_only_published_updates_are_visible_from_list_or_detail_routes(support_client, db_session):
    published = make_content(db_session)
    draft = make_content(db_session, is_active=0)
    future = make_content(db_session, published_at=utc_now_naive() + timedelta(days=1))
    regular = make_content(db_session, release_version=None, category="consulting")
    result = support_client.get("/api/v1/content/announcements").json()["data"]
    assert result["total"] == 1
    assert result["items"][0]["id"] == published.id
    assert result["items"][0]["published_at"].endswith("Z")
    assert support_client.get(f"/api/v1/content/announcements/{published.id}").status_code == 200
    for hidden in (draft, future):
        assert support_client.get(f"/api/v1/content/announcements/{hidden.id}").status_code == 404
        assert support_client.get(f"/api/v1/content/{hidden.id}").status_code == 404
    assert support_client.get(f"/api/v1/content/announcements/{regular.id}").status_code == 404
    home = support_client.get("/api/v1/content/home").json()["data"]
    assert [item["id"] for item in home] == [regular.id]
    assert support_client.get("/api/v1/content/announcements?page_size=101").status_code == 422


def test_empty_content_reads_do_not_create_demo_data(support_client, db_session):
    assert support_client.get("/api/v1/content/home").json()["data"] == []
    assert support_client.get("/api/v1/content/list", headers=auth("owner")).json()["data"] == []
    assert db_session.query(ContentItem).count() == 0


@pytest.mark.parametrize("published_at", [None, datetime(2099, 1, 1)])
def test_admin_can_publish_and_withdraw_an_update_without_exposing_drafts(support_client, db_session, published_at):
    draft = make_content(db_session, is_active=0, published_at=published_at)
    url = f"/api/v1/content/{draft.id}"
    assert support_client.put(url, json={"is_active": True}, headers=auth()).status_code == 403
    published = support_client.put(url, json={"is_active": True, "published_at": None}, headers=auth("owner"))
    assert published.status_code == 200
    assert published.json()["data"]["published_at"]
    assert support_client.get("/api/v1/content/announcements").json()["data"]["total"] == 1
    assert support_client.put(url, json={"is_active": False}, headers=auth("owner")).status_code == 200
    assert support_client.get(f"/api/v1/content/announcements/{draft.id}").status_code == 404


def test_publication_timezone_is_normalized_and_invalid_updates_are_rejected(db_session):
    created = content_service.save_content(db_session, ContentItemCreate(
        category="notice", title="更新", summary="摘要", body="正文", release_version="1.5.1",
        published_at=datetime(2026, 10, 25, 20, tzinfo=timezone(timedelta(hours=8))),
    ))
    assert created["published_at"] == datetime(2026, 10, 25, 12, tzinfo=timezone.utc)
    with pytest.raises(AppException):
        content_service.save_content(db_session, ContentItemUpdate(title=None), created["id"])
    with pytest.raises(ValidationError):
        ContentItemCreate(category="notice", title="  ", summary="摘要", body="正文")


def test_incremental_migration_preserves_existing_users_and_content():
    path = Path(__file__).resolve().parents[1] / "alembic/versions/0008_feedback_announcements.py"
    spec = importlib.util.spec_from_file_location("feedback_migration_test", path)
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE users (id INTEGER PRIMARY KEY)"))
        connection.execute(text("INSERT INTO users VALUES (7)"))
        connection.execute(text("CREATE TABLE content_items (id INTEGER PRIMARY KEY, category VARCHAR(20), title VARCHAR(128), summary VARCHAR(255), body TEXT, is_active INTEGER, sort_order INTEGER, created_at DATETIME, updated_at DATETIME)"))
        connection.execute(text("INSERT INTO content_items (id, title, body, is_active) VALUES (5, '原有内容', '保留正文', 1)"))
        migration.op = Operations(MigrationContext.configure(connection))
        migration.upgrade()
        assert connection.execute(text("SELECT id FROM users")).scalar_one() == 7
        assert connection.execute(text("SELECT body FROM content_items WHERE id=5")).scalar_one() == "保留正文"
        draft = connection.execute(text("SELECT is_active, published_at FROM content_items WHERE release_version='1.5.1'")).one()
        assert tuple(draft) == (0, None)
        assert "feedback" in inspect(connection).get_table_names()
        assert inspect(connection).get_foreign_keys("feedback")[0]["name"] == "fk_feedback_user"


def load_announcement_migration(db_session, filename):
    path = Path(__file__).resolve().parents[1] / "alembic" / "versions" / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)
    migration.op = Operations(MigrationContext.configure(db_session.connection()))
    return migration


@pytest.mark.parametrize("existing_state", ["draft", "published", "missing"])
def test_release_1_5_5_migration_updates_notice_and_schedules_beijing_date(db_session, monkeypatch, existing_state):
    previous = make_content(db_session, release_version="1.5.4", published_at=datetime(2026, 10, 30))
    existing = None
    if existing_state != "missing":
        existing = make_content(
            db_session, release_version="1.5.5", summary="新增管理员功能", body="旧草稿正文",
            is_active=int(existing_state == "published"),
            published_at=datetime(2026, 11, 1) if existing_state == "published" else None,
        )
    original_id = existing.id if existing else None
    original_created_at = existing.created_at if existing else None
    migration = load_announcement_migration(db_session, "0014_release_1_5_5_announcement.py")
    migration.upgrade()
    migration.upgrade()
    db_session.expire_all()

    notice = db_session.query(ContentItem).filter_by(category="notice", release_version="1.5.5").one()
    assert notice.title == "1.5.5 更新公告"
    assert notice.summary == notice.body == "新增了一些功能"
    assert notice.is_active == 1
    assert notice.published_at == datetime(2026, 11, 1, 16)
    if original_id is not None:
        assert (notice.id, notice.created_at) == (original_id, original_created_at)
    assert previous.body == "第一项\n第二项" and previous.published_at == datetime(2026, 10, 30)

    monkeypatch.setattr(content_service, "utc_now_naive", lambda: datetime(2026, 11, 1, 15, 59, 59))
    assert [item["id"] for item in content_service.list_announcements(db_session, page=1, page_size=20)["items"]] == [previous.id]
    with pytest.raises(AppException):
        content_service.get_announcement(db_session, notice.id)
    monkeypatch.setattr(content_service, "utc_now_naive", lambda: datetime(2026, 11, 1, 16))
    listed = content_service.list_announcements(db_session, page=1, page_size=20)["items"]
    assert [item["id"] for item in listed] == [notice.id, previous.id]
    assert content_service.get_announcement(db_session, notice.id)["body"] == "新增了一些功能"


def test_release_1_6_3_creates_one_draft_and_keeps_the_published_record(support_client, db_session):
    previous = make_content(db_session, release_version="1.6.0")
    revision_file = "0015_release_1_6_3_announcement.py"
    migration = load_announcement_migration(db_session, revision_file)
    migration.upgrade()
    migration.upgrade()
    db_session.commit()

    notice = db_session.query(ContentItem).filter_by(category="notice", release_version="1.6.3").one()
    assert notice.title == "老外一点通 v1.6.3 更新公告"
    assert notice.summary == "更新练习题库，优化登录流程，修复部分情况下的页面崩溃问题。"
    assert notice.body == (
        "老外一点通 v1.6.3 已上线。本次更新包括以下内容。\n\n"
        "- 题库更新。练习题库已更新，进入“刷题”即可开始练习。\n"
        "- 登录优化。改进了登录流程和登录状态处理，让登录体验更顺畅。\n"
        "- 稳定性修复。修复了部分情况下可能导致页面崩溃的问题。\n\n"
        "感谢大家使用老外一点通。更新后如果遇到问题，或有小程序建议，欢迎在“我的”页面打开“用户反馈”，"
        "告诉我们出问题的页面和当时的操作，方便我们尽快定位。"
    )
    assert (notice.is_active, notice.published_at) == (0, None)
    public_list = "/api/v1/content/announcements"
    public_detail = f"{public_list}/{notice.id}"
    assert [item["id"] for item in support_client.get(public_list).json()["data"]["items"]] == [previous.id]
    assert support_client.get(public_detail).status_code == 404

    response = support_client.put(
        f"/api/v1/content/{notice.id}", json={"is_active": True, "published_at": None}, headers=auth("owner"),
    )
    assert response.status_code == 200
    published = support_client.get(public_detail).json()["data"]
    assert published["published_at"] is not None
    assert published["body"] == notice.body

    migration = load_announcement_migration(db_session, revision_file)
    migration.upgrade()
    migration.downgrade()
    db_session.commit()
    assert db_session.query(ContentItem).count() == 2
    assert support_client.get(public_detail).json()["data"] == published


def test_release_1_6_4_prepares_one_draft_and_preserves_publication_and_display(support_client, db_session):
    previous = make_content(db_session, release_version="1.6.3")
    revision_file = "0017_release_1_6_4_announcement.py"
    migration = load_announcement_migration(db_session, revision_file)
    migration.upgrade()
    migration.upgrade()
    db_session.commit()
    notice = db_session.query(ContentItem).filter_by(category="notice", release_version="1.6.4").one()
    assert notice.title == "老外一点通 v1.6.4 更新公告"
    assert notice.summary == "CSCA 题库新增英文版，支持做题时切换中英文；新增昵称设置提示与更新公告提醒。"
    for content in ("英文题干、选项和解析", "已选答案、答题进度和计时", "稍后设置", "我已知晓", "我要反馈", "重复弹出"):
        assert content in notice.body
    assert (notice.is_active, notice.published_at) == (0, None)
    public_url = f"/api/v1/content/announcements/{notice.id}"
    assert support_client.get(public_url).status_code == 404
    assert support_client.get("/api/v1/content/announcements/pending", headers=auth()).json()["data"]["id"] == previous.id

    edited_body = notice.body + "\n运营补充说明。"
    published = support_client.put(
        f"/api/v1/content/{notice.id}", json={"body": edited_body, "is_active": True, "published_at": None}, headers=auth("owner"),
    )
    assert published.status_code == 200
    assert support_client.get(public_url).json()["data"]["body"] == edited_body
    assert support_client.post(f"/api/v1/content/announcements/{notice.id}/displayed", headers=auth()).status_code == 200

    migration = load_announcement_migration(db_session, revision_file)
    migration.upgrade()
    migration.downgrade()
    db_session.commit()
    assert db_session.query(ContentItem).count() == 2
    assert support_client.get(public_url).json()["data"]["body"] == edited_body
    assert support_client.get("/api/v1/content/announcements/pending", headers=auth()).json()["data"]["id"] == previous.id
