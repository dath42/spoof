from sqlalchemy import select

from src.api.web.tariffication.application.repo_dto.nomenclatures import (
    GetNomenclatureParentsRepoOutput,
    NomenclaturesParentRepoDTO,
)
from src.api.web.tariffication.application.repositories.nomenclatures import NomenclaturesForReadAbstractRepo
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.tariffication.adapters.db.models.reference_books import NomenclatureParent


class NomenclaturesForReadAlchemyRepo(NomenclaturesForReadAbstractRepo, AlchemyBaseRepo):
    async def get_nomenclature_parents(self) -> GetNomenclatureParentsRepoOutput:
        async with self.session_manager.use_session() as session:
            repo_parent_rows = (
                await session.execute(
                    select(
                        NomenclatureParent.id,
                        NomenclatureParent.name,
                        NomenclatureParent.parent_id,
                    ).order_by(
                        NomenclatureParent.nested_depth.asc(),
                    )
                )
            ).all()

        all_parents = {}
        top_level_parents = []
        for repo_parent_row in repo_parent_rows:
            parent = NomenclaturesParentRepoDTO(id=repo_parent_row.id, name=repo_parent_row.name, children=[])
            all_parents[repo_parent_row.id] = parent

            if repo_parent_row.parent_id:
                all_parents[repo_parent_row.parent_id].children.append(parent)
            else:
                top_level_parents.append(parent)

        return GetNomenclatureParentsRepoOutput(parents=top_level_parents)


class NomenclaturesForReadInMemoryRepo(NomenclaturesForReadAbstractRepo):
    def __init__(self):
        super().__init__()
        self.nomenclature_parents: list[NomenclaturesParentRepoDTO] = []

    async def get_nomenclature_parents(self) -> GetNomenclatureParentsRepoOutput:
        return GetNomenclatureParentsRepoOutput(parents=self.nomenclature_parents)
