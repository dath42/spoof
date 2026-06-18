from abc import ABC

from src.api.web.tariffication.application.repositories.cartographic_polygons import (
    CartographicPolygonsForReadAbstractRepo,
)
from src.api.web.tariffication.application.repositories.checkpoints import CheckpointsForReadAbstractRepo
from src.api.web.tariffication.application.repositories.delivery_rates import DeliveryRatesForReadAbstractRepo
from src.api.web.tariffication.application.repositories.nomenclatures import NomenclaturesForReadAbstractRepo
from src.api.web.tariffication.application.repositories.railway_stations import RailwayStationsForReadAbstractRepo
from src.api.web.tariffication.application.repositories.regions import RegionsForReadAbstractRepo
from src.api.web.tariffication.application.repositories.vehicle_types import (
    VehicleTypesForReadAbstractRepo,
)


class TarifficationForReadAbstractRepo(
    CheckpointsForReadAbstractRepo,
    RailwayStationsForReadAbstractRepo,
    NomenclaturesForReadAbstractRepo,
    CartographicPolygonsForReadAbstractRepo,
    VehicleTypesForReadAbstractRepo,
    RegionsForReadAbstractRepo,
    DeliveryRatesForReadAbstractRepo,
    ABC,
):
    """Композиция абстрактных репозиториев конкретных модулей"""
