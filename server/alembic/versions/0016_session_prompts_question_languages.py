"""Account prompts and bilingual question content.

Revision ID: 0016_prompts_languages
Revises: 0015_release_1_6_3
"""

from alembic import op
import sqlalchemy as sa

revision = "0016_prompts_languages"
down_revision = "0015_release_1_6_3"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("nickname_set", sa.Boolean(), nullable=False, server_default="0"))
    op.execute(sa.text("UPDATE users SET nickname_set = 1 WHERE nickname IS NOT NULL AND nickname <> '' AND nickname <> '留学同学'"))
    op.add_column("questions", sa.Column("translations", sa.JSON(), nullable=True,
                                      comment="Language variants of the same bank question"))
    op.create_table(
        "announcement_displays",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", name="fk_announcement_display_user", ondelete="CASCADE"), nullable=False),
        sa.Column("content_id", sa.Integer(), sa.ForeignKey("content_items.id", name="fk_announcement_display_content", ondelete="CASCADE"), nullable=False),
        sa.Column("displayed_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "content_id", name="uk_announcement_display"),
    )
    op.create_index("idx_announcement_display_content", "announcement_displays", ["content_id"])


def downgrade():
    op.drop_table("announcement_displays")
    op.drop_column("questions", "translations")
    op.drop_column("users", "nickname_set")
