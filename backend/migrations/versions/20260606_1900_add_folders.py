"""add folders

Revision ID: 20260606_1900
Revises: 20260606_1215
Create Date: 2026-06-06 19:00:00
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260606_1900"
down_revision: str | None = "20260606_1215"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "folders",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_folders_user_id", "folders", ["user_id"], unique=False)
    op.add_column("saved_texts", sa.Column("folder_id", sa.String(length=36), nullable=True))
    op.create_foreign_key(
        "fk_saved_texts_folder_id_folders",
        "saved_texts",
        "folders",
        ["folder_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_saved_texts_folder_id_folders", "saved_texts", type_="foreignkey")
    op.drop_column("saved_texts", "folder_id")
    op.drop_index("ix_folders_user_id", table_name="folders")
    op.drop_table("folders")
