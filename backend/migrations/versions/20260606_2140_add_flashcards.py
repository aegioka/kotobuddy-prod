"""add flashcards

Revision ID: 20260606_2140
Revises: 20260606_1900
Create Date: 2026-06-06 21:40:00
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260606_2140"
down_revision: str | None = "20260606_1900"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "flashcards",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("lemma", sa.String(length=255), nullable=False),
        sa.Column("surface", sa.String(length=255), nullable=False),
        sa.Column("reading", sa.String(length=255), nullable=True),
        sa.Column("part_of_speech", sa.String(length=255), nullable=False),
        sa.Column("definition", sa.Text(), nullable=True),
        sa.Column("source_text_id", sa.String(length=36), sa.ForeignKey("saved_texts.id"), nullable=True),
        sa.Column("source_title", sa.String(length=160), nullable=True),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ease_factor", sa.Float(), nullable=False, server_default="2.5"),
        sa.Column("interval_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("review_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("lapses", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_flashcards_user_id", "flashcards", ["user_id"], unique=False)
    op.create_index("ix_flashcards_user_id_lemma", "flashcards", ["user_id", "lemma"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_flashcards_user_id_lemma", table_name="flashcards")
    op.drop_index("ix_flashcards_user_id", table_name="flashcards")
    op.drop_table("flashcards")
