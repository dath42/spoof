from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.domain.delivery_rate.repo import DeliveryRatesAbstractRepo
from src.tariffication.domain.delivery_rate.repo_dto import CreateDeliveryRateRepoInput, DirectionCostRepoDTO
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.argument import CreateDeliveryRateArgument
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.domain_event import (
    DeliveryRateCreatedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.result import (
    CreateDeliveryRateDomainResult,
    DeliveryRateDomainResultDTO,
)
from src.tariffication.domain.delivery_rate.services.rules import (
    ProductGroupsExist,
    RailwayStationsExist,
    RegionsExist,
    VehicleTypesExist,
)


class CreateDeliveryRateDomainService(AbstractDomainService[DeliveryRatesAbstractRepo]):
    """Создание тарифа доставки"""

    async def execute(self, argument: CreateDeliveryRateArgument) -> CreateDeliveryRateDomainResult:
        await self._check_objects_exist(argument)
        result = await self.repo.create(dto=self._build_repo_input(argument))
        return CreateDeliveryRateDomainResult(
            data=DeliveryRateDomainResultDTO(id=result.id),
            events=[DeliveryRateCreatedDomainEvent(id=result.id)],
            message=f'Создан тариф доставки id={result.id}',
        )

    @staticmethod
    def _build_repo_input(argument: CreateDeliveryRateArgument) -> CreateDeliveryRateRepoInput:
        return CreateDeliveryRateRepoInput(
            user_id=argument.user_id,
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
                    vehicle_type_id=direction_cost.vehicle_type_id,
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

    async def _check_objects_exist(self, argument: CreateDeliveryRateArgument):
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
        vehicle_type_ids = [direction_price.vehicle_type_id for direction_price in argument.direction_costs]
        product_group_ids = []
        for direction_price in argument.direction_costs:
            product_group_ids.extend(direction_price.product_group_ids)

        await self.check_rules(
            rules=[
                RegionsExist(ids=regions_ids, repo=self.repo),
                RailwayStationsExist(ids=railway_station_ids, repo=self.repo),
                VehicleTypesExist(ids=vehicle_type_ids, repo=self.repo),
                ProductGroupsExist(ids=product_group_ids, repo=self.repo),
            ]
        )
