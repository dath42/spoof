from __future__ import annotations

from sqlalchemy import Float, LargeBinary, Unicode
from sqlalchemy.orm import Mapped, mapped_column

from src.shared_kernel.adapters.db.model_base import Base


class SchedulerJobStoreBase(Base):
    """Абстрактная ORM-модель таблицы хранилища задач APScheduler (SQLAlchemyJobStore).

    У каждого домена — свой наследник с отдельной схемой БД; планировщик сериализует
    состояние задач (id, next_run_time, job_state) для сохранения состояния задач между перезапусками.
    """

    __tablename__ = 'scheduler_jobs'
    __abstract__ = True

    id: Mapped[str] = mapped_column(Unicode(191), primary_key=True)
    next_run_time: Mapped[float] = mapped_column(Float(25), index=True)
    job_state: Mapped[LargeBinary] = mapped_column(LargeBinary, nullable=False)
