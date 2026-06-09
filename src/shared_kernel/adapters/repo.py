import sqlalchemy as sa

from src.shared_kernel.adapters.db.model_base import Base
from src.shared_kernel.adapters.db.session_manager import AbstractSessionManager
from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput


class AlchemyBaseRepo(AbstractRepo):
    def __init__(self, session_manager: AbstractSessionManager):
        self.session_manager = session_manager

    async def objects_exist(self, *filters, model: type[Base], ids: list[int]) -> ObjectsExistRepoOutput:
        """Метод для проверки существования записей по списку id"""

        stmt = sa.select(model.id).where(model.id.in_(ids), *filters)
        async with self.session_manager.use_session() as session:
            existing_ids = (await session.scalars(stmt)).all()
        missing_ids = set(ids) - set(existing_ids)
        if missing_ids:
            return ObjectsExistRepoOutput(
                is_exist=False,
                missing_ids=tuple(missing_ids),
            )
        return ObjectsExistRepoOutput(
            is_exist=True,
            missing_ids=None,
        )

    async def object_exists(self, *filters, model: type[Base], id_: int) -> bool:
        """Метод для проверки существования записи по id"""

        stmt = sa.select(sa.exists().where(model.id == id_, *filters))
        async with self.session_manager.use_session() as session:
            return bool(await session.scalar(stmt))
