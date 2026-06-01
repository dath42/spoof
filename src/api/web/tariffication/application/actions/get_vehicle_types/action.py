from src.api.web.tariffication.application.actions.get_vehicle_types.query import GetVehicleTypesQuery
from src.api.web.tariffication.application.actions.get_vehicle_types.result import (
    GetVehicleTypesResult,
    VehicleTypeResultDTO,
)
from src.api.web.tariffication.application.repo_dto.vehicle_types import (
    GetVehicleTypesRepoOutput,
    VehicleTypeRepoOutputDTO,
)
from src.api.web.tariffication.application.repositories.vehicle_types import VehicleTypesForReadAbstractRepo
from src.api.web.tariffication.common_enums import BodyTypeEnum, LoadCapacityTypeEnum
from src.shared_kernel.application.abstract_action import AbstractQueryAction


class GetVehicleTypesAction(AbstractQueryAction[VehicleTypesForReadAbstractRepo, None]):
    """Экшен для получения списка видов транспортных средств."""

    async def execute_query(self, query: GetVehicleTypesQuery) -> GetVehicleTypesResult:
        try:
            async with self.uow.use_session():
                repo_output = await self.repo.get_vehicle_types(repo_input=query.to_repo_input())
        except Exception:
            self.logger.error('При получении списка видов транспортных средств возникла ошибка')
            raise

        return self._build_result(repo_output)

    def _build_result(self, repo_output: GetVehicleTypesRepoOutput) -> GetVehicleTypesResult:
        return GetVehicleTypesResult(
            vehicle_types=[self._map_vehicle_type(vehicle_type) for vehicle_type in repo_output.vehicle_types],
            total_count=repo_output.total_count,
        )

    @staticmethod
    def _map_vehicle_type(repo_vehicle_type: VehicleTypeRepoOutputDTO) -> VehicleTypeResultDTO:
        return VehicleTypeResultDTO(
            id=repo_vehicle_type.id,
            name=repo_vehicle_type.name,
            body_type=BodyTypeEnum(repo_vehicle_type.body_type),
            volume=repo_vehicle_type.volume,
            volume_uom=repo_vehicle_type.volume_uom,
            lifting_capacity=repo_vehicle_type.lifting_capacity,
            lifting_capacity_uom=repo_vehicle_type.lifting_capacity_uom,
            is_delivery_allowed=repo_vehicle_type.is_delivery_allowed,
            is_pickup_allowed=repo_vehicle_type.is_pickup_allowed,
            is_manipulator=repo_vehicle_type.is_manipulator,
            load_capacity_type=LoadCapacityTypeEnum(repo_vehicle_type.load_capacity_type),
        )
