from src.shared_kernel.domain.abstract_rules import AbstractDomainServiceRule
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.domain.delivery_rate.repo import DeliveryRatesAbstractRepo


class RegionsExist(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'REGIONS_EXIST'
    message = 'Один или несколько регионов не найдены.'

    def __init__(self, ids: list[int], repo: DeliveryRatesAbstractRepo):
        self.ids = ids
        self.repo = repo

    async def is_broken(self) -> bool:
        return not await self.repo.regions_exist(self.ids)


class RailwayStationsExist(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'RAILWAY_STATIONS_EXIST'
    message = 'Одина или несколько ЖД станций не найдены.'

    def __init__(self, ids: list[int], repo: DeliveryRatesAbstractRepo):
        self.ids = ids
        self.repo = repo

    async def is_broken(self) -> bool:
        return not await self.repo.railway_stations_exist(self.ids)


class VehicleTypesExist(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'VEHICLE_TYPES_EXIST'
    message = 'Один или несколько видов транспортных средств не найдены.'

    def __init__(self, ids: list[int], repo: DeliveryRatesAbstractRepo):
        self.ids = ids
        self.repo = repo

    async def is_broken(self) -> bool:
        return not await self.repo.vehicle_types_exist(self.ids)


class ProductGroupsExist(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'PRODUCT_GROUPS_EXIST'
    message = 'Одна или несколько групп товаров не найдены.'

    def __init__(self, ids: list[int], repo: DeliveryRatesAbstractRepo):
        self.ids = ids
        self.repo = repo

    async def is_broken(self) -> bool:
        return not await self.repo.product_groups_exist(self.ids)
