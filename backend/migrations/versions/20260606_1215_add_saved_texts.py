"""add saved texts

Revision ID: 20260606_1215
Revises: 20260605_2045
Create Date: 2026-06-06 12:15:00
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260606_1215"
down_revision: str | None = "20260605_2045"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "saved_texts",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_saved_texts_user_id", "saved_texts", ["user_id"], unique=False)

    op.create_table(
        "text_tokens",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("saved_text_id", sa.String(length=36), sa.ForeignKey("saved_texts.id"), nullable=False),
        sa.Column("token_order", sa.Integer(), nullable=False),
        sa.Column("surface", sa.String(length=255), nullable=False),
        sa.Column("lemma", sa.String(length=255), nullable=False),
        sa.Column("reading", sa.String(length=255), nullable=True),
        sa.Column("part_of_speech", sa.String(length=255), nullable=False),
        sa.Column("definition", sa.Text(), nullable=True),
        sa.Column("start_index", sa.Integer(), nullable=False),
        sa.Column("end_index", sa.Integer(), nullable=False),
    )
    op.create_index("ix_text_tokens_saved_text_id", "text_tokens", ["saved_text_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_text_tokens_saved_text_id", table_name="text_tokens")
    op.drop_table("text_tokens")
    op.drop_index("ix_saved_texts_user_id", table_name="saved_texts")
    op.drop_table("saved_texts")
