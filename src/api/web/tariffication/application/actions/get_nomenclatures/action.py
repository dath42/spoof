from src.api.web.tariffication.application.actions.get_nomenclatures.query import GetNomenclaturesQuery
from src.api.web.tariffication.application.actions.get_nomenclatures.result import (
    GetNomenclaturesResult,
    NomenclatureResultDTO,
)
from src.api.web.tariffication.application.repo_dto.nomenclatures import (
    GetNomenclaturesRepoInput,
    GetNomenclaturesRepoOutput,
)
from src.api.web.tariffication.application.repositories.nomenclatures import NomenclaturesForReadAbstractRepo
from src.shared_kernel.application.abstract_action import AbstractQueryAction


class GetNomenclaturesAction(AbstractQueryAction[NomenclaturesForReadAbstractRepo, None]):
    """Экшен для получения списка Номенклатур"""

    async def execute_query(self, query: GetNomenclaturesQuery) -> GetNomenclaturesResult:
        try:
            repo_input = GetNomenclaturesRepoInput(
                search_str=query.search_str,
                parent_id=query.parent_id,
                pagination=query.pagination,
                sort_fields=query.sort_fields,
            )
            async with self.uow.use_session():
                repo_output = await self.repo.get_nomenclatures(input=repo_input)
        except Exception:
            self.logger.error('При получении списка Номенклатур возникла ошибка')
            raise

        return self._build_result(repo_output)

    def _build_result(self, repo_output: GetNomenclaturesRepoOutput) -> GetNomenclaturesResult:
        return GetNomenclaturesResult(
            total_count=repo_output.total_count,
            nomenclatures=[
                NomenclatureResultDTO(
                    id=repo_nomenclature.id,
                    name=repo_nomenclature.name,
                    code=repo_nomenclature.code,
                )
                for repo_nomenclature in repo_output.nomenclatures
            ],
        )
