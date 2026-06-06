"""add review logs

Revision ID: 20260606_2245
Revises: 20260606_2140
Create Date: 2026-06-06 22:45:00
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260606_2245"
down_revision: str | None = "20260606_2140"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "review_logs",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("flashcard_id", sa.String(length=36), sa.ForeignKey("flashcards.id"), nullable=False),
        sa.Column("response", sa.String(length=16), nullable=False),
        sa.Column("previous_due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("new_due_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("previous_interval_days", sa.Integer(), nullable=False),
        sa.Column("new_interval_days", sa.Integer(), nullable=False),
        sa.Column("previous_ease_factor", sa.Float(), nullable=False),
        sa.Column("new_ease_factor", sa.Float(), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_review_logs_user_id", "review_logs", ["user_id"], unique=False)
    op.create_index("ix_review_logs_flashcard_id", "review_logs", ["flashcard_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_review_logs_flashcard_id", table_name="review_logs")
    op.drop_index("ix_review_logs_user_id", table_name="review_logs")
    op.drop_table("review_logs")
