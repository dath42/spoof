from abc import abstractmethod

from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.tariffication.domain.delivery_rate.repo_dto import CreateDeliveryRateRepoInput, CreateDeliveryRateRepoOutput


class DeliveryRatesAbstractRepo(AbstractRepo):
    """Абстрактный репозиторий тарифа доставки"""

    @abstractmethod
    async def create(self, dto: CreateDeliveryRateRepoInput) -> CreateDeliveryRateRepoOutput:
        """Создание тарифа доставки"""

    @abstractmethod
    async def railway_stations_exist(self, ids: list[int]) -> bool:
        """Проверка наличия списка ЖД станций"""

    @abstractmethod
    async def regions_exist(self, ids: list[int]) -> bool:
        """Проверка наличия списка регионов"""

    @abstractmethod
    async def vehicle_types_exist(self, ids: list[int]) -> bool:
        """Проверка наличия списка видов ТС"""

    @abstractmethod
    async def product_groups_exist(self, ids: list[int]) -> bool:
        """Проверка наличия списка групп товаров"""
