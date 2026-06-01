from src.api.web.tariffication.adapters.repositories.geographic_rules import (
    GeographicRulesForReadAlchemyRepo,
    GeographicRulesForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.nomenclatures import (
    NomenclaturesForReadAlchemyRepo,
    NomenclaturesForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.railway_stations import (
    RailwayStationsForReadAlchemyRepo,
    RailwayStationsForReadInMemoryRepo,
)
from src.api.web.tariffication.adapters.repositories.vehicle_types import (
    VehicleTypesForReadAlchemyRepo,
    VehicleTypesForReadInMemoryRepo,
)
from src.shared_kernel.adapters.repo import AlchemyBaseRepo


class TarifficationForReadAlchemyRepo(
    RailwayStationsForReadAlchemyRepo,
    NomenclaturesForReadAlchemyRepo,
    GeographicRulesForReadAlchemyRepo,
    VehicleTypesForReadAlchemyRepo,
    AlchemyBaseRepo,
):
    """Композиция реализаций репозиториев конкретных модулей"""


class TarifficationForReadInMemoryRepo(
    RailwayStationsForReadInMemoryRepo,
    NomenclaturesForReadInMemoryRepo,
    GeographicRulesForReadInMemoryRepo,
    VehicleTypesForReadInMemoryRepo,
):
    """Композиция реализаций in-memory репозиториев конкретных модулей для тестов"""

    def __init__(self):
        super().__init__()
