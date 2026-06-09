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
        self._details: dict[str, list[int]] = {}

    @property
    def details(self) -> dict[str, list[int]]:
        return self._details

    async def is_broken(self) -> bool:
        result = await self.repo.regions_exist(self.ids)
        if result.is_exist:
            return False
        if result.missing_ids:
            self._details['ids'] = list(result.missing_ids)
        return True


class RailwayStationsExist(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'RAILWAY_STATIONS_EXIST'
    message = 'Одна или несколько ЖД станций не найдены.'

    def __init__(self, ids: list[int], repo: DeliveryRatesAbstractRepo):
        self.ids = ids
        self.repo = repo
        self._details: dict[str, list[int]] = {}

    @property
    def details(self) -> dict[str, list[int]]:
        return self._details

    async def is_broken(self) -> bool:
        result = await self.repo.railway_stations_exist(self.ids)
        if result.is_exist:
            return False
        if result.missing_ids:
            self._details['ids'] = list(result.missing_ids)
        return True


class VehicleTypesExist(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'VEHICLE_TYPES_EXIST'
    message = 'Один или несколько видов транспортных средств не найдены.'

    def __init__(self, ids: list[int], repo: DeliveryRatesAbstractRepo):
        self.ids = ids
        self.repo = repo
        self._details: dict[str, list[int]] = {}

    @property
    def details(self) -> dict[str, list[int]]:
        return self._details

    async def is_broken(self) -> bool:
        result = await self.repo.vehicle_types_exist(self.ids)
        if result.is_exist:
            return False
        if result.missing_ids:
            self._details['ids'] = list(result.missing_ids)
        return True


class ProductGroupsExist(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'PRODUCT_GROUPS_EXIST'
    message = 'Одна или несколько групп товаров не найдены.'

    def __init__(self, ids: list[int], repo: DeliveryRatesAbstractRepo):
        self.ids = ids
        self.repo = repo
        self._details: dict[str, list[int]] = {}

    @property
    def details(self) -> dict[str, list[int]]:
        return self._details

    async def is_broken(self) -> bool:
        result = await self.repo.product_groups_exist(self.ids)
        if result.is_exist:
            return False
        if result.missing_ids:
            self._details['ids'] = list(result.missing_ids)
        return True


class DeliveryRateExists(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'DELIVERY_RATE_EXISTS'
    message = 'Тариф доставки не найден.'

    def __init__(self, id_: int, repo: DeliveryRatesAbstractRepo):
        self.id_ = id_
        self.repo = repo

    async def is_broken(self) -> bool:
        return not await self.repo.exists(self.id_)
