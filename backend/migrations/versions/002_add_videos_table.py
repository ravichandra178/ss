"""add videos table

Revision ID: 2
Revision Note: ""

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "2"
down_revision = "1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "videos",
        sa.Column("id", sa.Integer(), nullable=False, primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("duration", sa.Float(), nullable=True),
        sa.Column("release_year", sa.Integer(), nullable=True),
        sa.Column("rating", sa.String(10), nullable=True),
        sa.Column("genre", sa.String(100), nullable=True),
        sa.Column("tags", sa.ARRAY(sa.String()), nullable=True),
        sa.Column("stream_url", sa.String(2048), nullable=True),
        sa.Column("thumbnail_url", sa.String(2048), nullable=True),
        sa.Column("object_key", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_onupdate=sa.func.now()),
    )
    op.create_index("ix_videos_id", "videos", ["id"], unique=False)


def downgrade() -> None:
    op.drop_table("videos")