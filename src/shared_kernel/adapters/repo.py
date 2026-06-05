import sqlalchemy as sa

from src.shared_kernel.adapters.db.model_base import Base
from src.shared_kernel.adapters.db.session_manager import AbstractSessionManager
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class AlchemyBaseRepo(AbstractRepo):
    def __init__(self, session_manager: AbstractSessionManager):
        self.session_manager = session_manager

    async def objects_exist(self, *filters, model: type[Base], ids: list[int]) -> tuple[bool, list[int] | None]:
        """Метод для проверки существования записей по списку id"""

        stmt = sa.select(model.id).where(model.id.in_(ids), *filters)
        async with self.session_manager.use_session() as session:
            existing_ids = (await session.scalars(stmt)).all()
        missing_ids = set(ids) - set(existing_ids)
        if missing_ids:
            return False, list(missing_ids)
        return True, None

    async def object_exists(self, *filters, model: type[Base], id_: int) -> bool:
        """Метод для проверки существования записи по id"""

        stmt = sa.exists().where(model.id == id_, *filters)
        async with self.session_manager.use_session() as session:
            return await session.scalar(stmt)
