from __future__ import annotations

from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.delivery_rate.common_events import DirectionCostDomainEventDTO
from src.tariffication.domain.delivery_rate.repo import DeliveryRatesAbstractRepo
from src.tariffication.domain.delivery_rate.repo_dto import (
    DeliveryRateRepoOutput,
    DirectionCostRepoDTO,
    UpdateDeliveryRateRepoInput,
)
from src.tariffication.domain.delivery_rate.services.rules import (
    DeliveryRateExists,
    ProductGroupsExist,
    RailwayStationsExist,
    RegionsExist,
    VehicleTypesExist,
)
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.argument import UpdateDeliveryRateArgument
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.domain_event import (
    DeliveryRateUpdatedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.result import UpdateDeliveryRateDomainResult


class UpdateDeliveryRateDomainService(AbstractDomainService[DeliveryRatesAbstractRepo]):
    """Обновление тарифа доставки"""

    async def execute(self, argument: UpdateDeliveryRateArgument) -> UpdateDeliveryRateDomainResult:
        await self._check_objects_exist(argument)
        result = await self.repo.update(dto=self._build_repo_input(argument))
        return UpdateDeliveryRateDomainResult(
            data=None,
            events=[self._build_domain_event_from_repo_dto(repo_dto=result)],
            message=f'Обновлен тариф доставки id={result.id}',
        )

    @staticmethod
    def _build_domain_event_from_repo_dto(repo_dto: DeliveryRateRepoOutput) -> DeliveryRateUpdatedDomainEvent:
        return DeliveryRateUpdatedDomainEvent(
            guid=repo_dto.guid,
            status=repo_dto.status,
            transportation_type=repo_dto.transportation_type,
            period_start_at=repo_dto.period_start_at,
            period_end_at=repo_dto.period_end_at,
            delivery_rule=repo_dto.delivery_rule,
            time_control_type=repo_dto.time_control_type,
            currency=repo_dto.currency,
            is_sum_with_vat=repo_dto.is_sum_with_vat,
            is_time_in_hours=repo_dto.is_time_in_hours,
            comment=repo_dto.comment,
            responsible_person_guid=repo_dto.responsible_person_guid,
            region_guids=repo_dto.region_guids,
            railway_station_guids=repo_dto.railway_station_guids,
            direction_costs=tuple(
                DirectionCostDomainEventDTO(
                    region_guid=direction_cost.region_guid,
                    railway_station_guid=direction_cost.railway_station_guid,
                    vehicle_type_guids=direction_cost.vehicle_type_guids,
                    product_group_guids=direction_cost.product_group_guids,
                    customer_delivery_cost=direction_cost.customer_delivery_cost,
                    expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                    vat=direction_cost.vat,
                    gross_weight=direction_cost.gross_weight,
                    search_time=direction_cost.search_time,
                    delivery_time=direction_cost.delivery_time,
                )
                for direction_cost in repo_dto.direction_costs
            ),
        )

    @staticmethod
    def _build_repo_input(argument: UpdateDeliveryRateArgument) -> UpdateDeliveryRateRepoInput:
        return UpdateDeliveryRateRepoInput(
            id=argument.id,
            railway_station_ids=argument.railway_station_ids,
            region_ids=argument.region_ids,
            period_start_at=argument.period_start_at,
            period_end_at=argument.period_end_at,
            time_control_type=argument.time_control_type,
            transportation_type=argument.transportation_type,
            delivery_rule=argument.delivery_rule,
            comment=argument.comment,
            currency=argument.currency,
            is_sum_with_vat=argument.is_sum_with_vat,
            is_time_in_hours=argument.is_time_in_hours,
            direction_costs=tuple(
                DirectionCostRepoDTO(
                    region_id=direction_cost.region_id,
                    railway_station_id=direction_cost.railway_station_id,
                    vehicle_type_ids=direction_cost.vehicle_type_ids,
                    product_group_ids=direction_cost.product_group_ids,
                    customer_delivery_cost=direction_cost.customer_delivery_cost,
                    expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                    vat=direction_cost.vat,
                    gross_weight=direction_cost.gross_weight,
                    search_time=direction_cost.search_time,
                    delivery_time=direction_cost.delivery_time,
                )
                for direction_cost in argument.direction_costs
            ),
        )

    async def _check_objects_exist(self, argument: UpdateDeliveryRateArgument):
        regions_ids = [
            direction_cost.region_id
            for direction_cost in argument.direction_costs
            if direction_cost.region_id is not None
        ]
        regions_ids.extend(argument.region_ids)
        railway_station_ids = [
            direction_cost.railway_station_id
            for direction_cost in argument.direction_costs
            if direction_cost.railway_station_id is not None
        ]
        railway_station_ids.extend(argument.railway_station_ids)
        vehicle_type_ids: list[int] = []
        for direction_price in argument.direction_costs:
            vehicle_type_ids.extend(direction_price.vehicle_type_ids)
        product_group_ids = []
        for direction_cost in argument.direction_costs:
            product_group_ids.extend(direction_cost.product_group_ids)

        await self.check_rules(
            rules=[
                DeliveryRateExists(id_=argument.id, repo=self.repo),
                RegionsExist(ids=regions_ids, repo=self.repo),
                RailwayStationsExist(ids=railway_station_ids, repo=self.repo),
                VehicleTypesExist(ids=vehicle_type_ids, repo=self.repo),
                ProductGroupsExist(ids=product_group_ids, repo=self.repo),
            ]
        )
