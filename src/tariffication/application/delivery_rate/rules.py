from src.shared_kernel.application.abstract_rule import AbstractApplicationRule
from src.shared_kernel.application.exceptions import InvalidCommandException
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.command import CreateDeliveryRateCommand
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.command import UpdateDeliveryRateCommand


class DirectionsCostExclusivePlace(AbstractApplicationRule):
    exception_class = InvalidCommandException
    exception_code = 'DIRECTIONS_COST_EXCLUSIVE_PLACE'
    message = 'У каждой стоимости по направлению должно быть указано ровно одно из: регион или ЖД-станция.'

    def __init__(self, cmd: CreateDeliveryRateCommand | UpdateDeliveryRateCommand):
        self.cmd = cmd

    async def is_broken(self) -> bool:
        for direction_cost in self.cmd.direction_costs:
            has_region = direction_cost.region_id is not None
            has_railway_station = direction_cost.railway_station_id is not None
            if has_region == has_railway_station:
                return True
        return False
