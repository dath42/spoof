from abc import abstractmethod

from src.api.web.tariffication.application.repo_dto.vehicle_types import (
    GetVehicleTypesRepoInput,
    GetVehicleTypesRepoOutput,
)
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class VehicleTypesForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_vehicle_types(self, repo_input: GetVehicleTypesRepoInput) -> GetVehicleTypesRepoOutput: ...
