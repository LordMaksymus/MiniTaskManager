from sqlalchemy import String, Text, Boolean

from sqlalchemy.orm import (
    Mapped,
    mapped_column
)

from app.db.session import Base

class TaskNote(Base):

    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    title: Mapped[str] = mapped_column(
        String(100)
    )

    text: Mapped[str] = mapped_column(
        Text
    )

    is_done: Mapped[bool] = mapped_column(
        default=False,
    )