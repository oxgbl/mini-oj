from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class UserProblemStatus(Base):
    __tablename__ = "user_problem_status"

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), primary_key=True)
    problem_id: Mapped[int] = mapped_column(Integer, ForeignKey("problems.id"), primary_key=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="attempted")
    best_submission_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("submissions.id"), nullable=True)
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
