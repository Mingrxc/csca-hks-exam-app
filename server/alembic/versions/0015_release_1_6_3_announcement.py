"""Prepare the approved 1.6.3 announcement as a draft."""
from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa

revision = "0015_release_1_6_3"
down_revision = "0014_release_1_5_5"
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
        "title": "老外一点通 v1.6.3 更新公告",
        "summary": "更新练习题库，优化登录流程，修复部分情况下的页面崩溃问题。",
        "body": (
            "老外一点通 v1.6.3 已上线。本次更新包括以下内容。\n\n"
            "- 题库更新。练习题库已更新，进入“刷题”即可开始练习。\n"
            "- 登录优化。改进了登录流程和登录状态处理，让登录体验更顺畅。\n"
            "- 稳定性修复。修复了部分情况下可能导致页面崩溃的问题。\n\n"
            "感谢大家使用老外一点通。更新后如果遇到问题，或有小程序建议，欢迎在“我的”页面打开“用户反馈”，"
            "告诉我们出问题的页面和当时的操作，方便我们尽快定位。"
        ),
        "release_version": "1.6.3",
        "published_at": None,
        "is_active": 0,
        "sort_order": 0,
        "created_at": now,
        "updated_at": now,
    }
    # 部署可能先于小程序上线，创建草稿并保留运营者已有的同版公告。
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
