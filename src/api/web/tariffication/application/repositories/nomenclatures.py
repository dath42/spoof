from abc import abstractmethod

from src.api.web.tariffication.application.repo_dto.nomenclatures import GetNomenclatureParentsRepoOutput
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class NomenclaturesForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_nomenclature_parents(self) -> GetNomenclatureParentsRepoOutput:
        """Получение папочной структуры Номенклатур"""
