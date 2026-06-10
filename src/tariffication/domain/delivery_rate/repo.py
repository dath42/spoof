from abc import abstractmethod

from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.tariffication.domain.delivery_rate.repo_dto import (
    ChangeDeliveryRateStatusRepoInput,
    ChangeDeliveryRateStatusRepoOutput,
    CreateDeliveryRateRepoInput,
    DeliveryRateRepoOutput,
    ExpireDeliveryRateRepoOutput,
    UpdateDeliveryRateRepoInput,
)


class DeliveryRatesAbstractRepo(AbstractRepo):
    """Абстрактный репозиторий тарифа доставки"""

    @abstractmethod
    async def create(self, dto: CreateDeliveryRateRepoInput) -> DeliveryRateRepoOutput:
        """Создание тарифа доставки"""

    @abstractmethod
    async def update(self, dto: UpdateDeliveryRateRepoInput) -> DeliveryRateRepoOutput:
        """Обновление тарифа доставки"""

    @abstractmethod
    async def change_status(self, dto: ChangeDeliveryRateStatusRepoInput) -> ChangeDeliveryRateStatusRepoOutput:
        """Изменение статуса тарифа доставки"""

    @abstractmethod
    async def exists(self, id_: int) -> bool:
        """Проверка наличия тарифа доставки"""

    @abstractmethod
    async def railway_stations_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        """Проверка наличия списка ЖД станций"""

    @abstractmethod
    async def regions_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        """Проверка наличия списка регионов"""

    @abstractmethod
    async def vehicle_types_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        """Проверка наличия списка видов ТС"""

    @abstractmethod
    async def product_groups_exist(self, ids: list[int]) -> ObjectsExistRepoOutput:
        """Проверка наличия списка групп товаров"""

    @abstractmethod
    async def expire_delivery_rates(self) -> list[ExpireDeliveryRateRepoOutput]:
        """Устанавливает статус EXPIRED для тарифов с истекшим сроком действия"""
