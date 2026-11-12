"""Prepare the 1.6.4 announcement as a draft."""
from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa

revision = "0017_release_1_6_4"
down_revision = "0016_prompts_languages"
branch_labels = None
depends_on = None


def upgrade():
    announcements = sa.table(
        "content_items",
        sa.column("category", sa.String(20)),
        sa.column("title", sa.String(128)),
        sa.column("summary", sa.String(255)),
        sa.column("body", sa.Text()),
        sa.column("release_version", sa.String(24)),
        sa.column("published_at", sa.DateTime()),
        sa.column("is_active", sa.Integer()),
        sa.column("sort_order", sa.Integer()),
        sa.column("created_at", sa.DateTime()),
        sa.column("updated_at", sa.DateTime()),
    )
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    values = {
        "category": "notice",
        "title": "老外一点通 v1.6.4 更新公告",
        "summary": "CSCA 题库新增英文版，支持做题时切换中英文；新增昵称设置提示与更新公告提醒。",
        "body": (
            "老外一点通 v1.6.4 已上线。本次更新带来了 CSCA 英文题库，也完善了登录后的资料设置和更新提醒。\n\n"
            "- CSCA 英文题库。新增英文题干、选项和解析。进入 CSCA 答题或错题重做页面，点击“English”即可切换英文，"
            "点击“中文”可随时切回。切换时会保留已选答案、答题进度和计时。\n"
            "- 昵称设置提示。尚未设置昵称的用户，登录后会收到设置提示。可以立即填写，也可以选择“稍后设置”，继续正常使用。\n"
            "- 更新公告提醒。登录后可直接查看新的更新公告，展示过的公告不再重复提醒。"
            "点击“我已知晓”可以关闭，点击“我要反馈”可以告诉我们遇到的问题或建议。\n"
            "- 提醒体验优化。修复了部分情况下更新公告可能重复弹出的问题。\n\n"
            "感谢大家使用老外一点通。如果发现英文题目、解析或页面使用中有需要改进的地方，"
            "欢迎通过公告中的“我要反馈”，或“我的”页面的“用户反馈”告诉我们。"
            "反馈题目问题时，请尽量附上科目、题目内容和当时的操作，方便我们核对和改进。"
        ),
        "release_version": "1.6.4",
        "published_at": None,
        "is_active": 0,
        "sort_order": 0,
        "created_at": now,
        "updated_at": now,
    }
    # 新版可用后再发布，保留运营者已编辑或发布的同版公告。
    exists = sa.exists(
        sa.select(announcements.c.release_version).where(
            announcements.c.category == values["category"],
            announcements.c.release_version == values["release_version"],
        )
    )
    source = sa.select(
        *(sa.literal(value, type_=announcements.c[key].type) for key, value in values.items())
    ).where(~exists)
    op.execute(announcements.insert().from_select(list(values), source))


def downgrade():
    # 回退应用时保留运营者可能已编辑或发布的公告。
    pass
