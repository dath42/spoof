from sqlalchemy.orm import Mapped, mapped_column

from src.shared_kernel.adapters.db.model_base import Base


# TODO: Удалить перед завершением задачи
class Test(Base):
    __tablename__ = 'test'
    id: Mapped[int] = mapped_column(primary_key=True)
