from src.api.web.tariffication.adapters.repositories.additional_transport_expenses import (
    AdditionalTransportExpensesForReadAlchemyRepo,
    AdditionalTransportExpensesForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.cartographic_polygons import (
    CartographicPolygonsForReadAlchemyRepo,
    CartographicPolygonsForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.checkpoints import (
    CheckpointsForReadAlchemyRepo,
    CheckpointsForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.delivery_rates import (
    DeliveryRatesForReadAlchemyRepo,
    DeliveryRatesForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.nomenclatures import (
    NomenclaturesForReadAlchemyRepo,
    NomenclaturesForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.product_groups import (
    ProductGroupsForReadAlchemyRepo,
    ProductGroupsForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.railway_stations import (
    RailwayStationsForReadAlchemyRepo,
    RailwayStationsForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.regions import (
    RegionsForReadAlchemyRepo,
    RegionsForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.vehicle_types import (
    VehicleTypesForReadAlchemyRepo,
    VehicleTypesForReadInMemoryRepo,
)
from src.shared_kernel.adapters.repo import AlchemyBaseRepo


class TarifficationForReadAlchemyRepo(
    CheckpointsForReadAlchemyRepo,
    RailwayStationsForReadAlchemyRepo,
    NomenclaturesForReadAlchemyRepo,
    CartographicPolygonsForReadAlchemyRepo,
    VehicleTypesForReadAlchemyRepo,
    ProductGroupsForReadAlchemyRepo,
    RegionsForReadAlchemyRepo,
    AdditionalTransportExpensesForReadAlchemyRepo,
    DeliveryRatesForReadAlchemyRepo,
    AlchemyBaseRepo,
):
    """Композиция реализаций репозиториев конкретных модулей"""


class TarifficationForReadInMemoryRepo(
    CheckpointsForReadInMemoryRepo,
    RailwayStationsForReadInMemoryRepo,
    NomenclaturesForReadInMemoryRepo,
    CartographicPolygonsForReadInMemoryRepo,
    VehicleTypesForReadInMemoryRepo,
    ProductGroupsForReadInMemoryRepo,
    RegionsForReadInMemoryRepo,
    AdditionalTransportExpensesForReadInMemoryRepo,
    DeliveryRatesForReadInMemoryRepo,
):
    """Композиция реализаций in-memory репозиториев конкретных модулей для тестов"""

    def __init__(self):
        super().__init__()
