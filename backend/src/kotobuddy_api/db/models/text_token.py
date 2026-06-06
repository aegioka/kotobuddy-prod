from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from kotobuddy_api.db.base import Base


class TextToken(Base):
    __tablename__ = "text_tokens"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    saved_text_id: Mapped[str] = mapped_column(
        ForeignKey("saved_texts.id"),
        index=True,
        nullable=False,
    )
    token_order: Mapped[int] = mapped_column(Integer, nullable=False)
    surface: Mapped[str] = mapped_column(String(255), nullable=False)
    lemma: Mapped[str] = mapped_column(String(255), nullable=False)
    reading: Mapped[str | None] = mapped_column(String(255), nullable=True)
    part_of_speech: Mapped[str] = mapped_column(String(255), nullable=False)
    definition: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_index: Mapped[int] = mapped_column(Integer, nullable=False)
    end_index: Mapped[int] = mapped_column(Integer, nullable=False)
    saved_text: Mapped["SavedText"] = relationship(back_populates="tokens")
