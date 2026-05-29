from src.api.web.tariffication.application.actions.get_nomenclature_parents.query import GetNomenclatureParentsQuery
from src.api.web.tariffication.application.actions.get_nomenclature_parents.result import (
    GetNomenclatureParentsResult,
    NomenclatureParentResultDTO,
)
from src.api.web.tariffication.application.repo_dto.nomenclatures import (
    GetNomenclatureParentsRepoOutput,
    NomenclaturesParentRepoDTO,
)
from src.api.web.tariffication.application.repositories.nomenclatures import NomenclaturesForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


class GetNomenclatureParentsAction(AbstractQueryAction[NomenclaturesForReadAbstractRepo, None]):
    """Экшен для получения структуры папок справочника Номенклатур"""

    async def execute_query(self, query: GetNomenclatureParentsQuery) -> GetNomenclatureParentsResult:
        try:
            async with self.uow.use_session():
                repo_output = await self.repo.get_nomenclature_parents()
        except Exception:
            self.logger.error('При получении структуры папок справочника Номенклатур возникла ошибка')
            raise

        return self._build_result(repo_output)

    def _build_result(self, repo_output: GetNomenclatureParentsRepoOutput) -> GetNomenclatureParentsResult:
        return GetNomenclatureParentsResult(
            parents=[
                NomenclatureParentResultDTO(
                    id=repo_parent_output.id,
                    name=repo_parent_output.name,
                    children=self._get_children(repo_parent_output),
                )
                for repo_parent_output in repo_output.parents
            ]
        )

    def _get_children(self, repo_parent_output: NomenclaturesParentRepoDTO) -> list[NomenclatureParentResultDTO]:
        return [
            NomenclatureParentResultDTO(
                id=repo_child.id,
                name=repo_child.name,
                children=self._get_children(repo_child),
            )
            for repo_child in repo_parent_output.children
        ]
