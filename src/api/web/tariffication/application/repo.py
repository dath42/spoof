from abc import ABC

from src.api.web.tariffication.application.repositories.geographic_rules import GeographicRulesForReadAbstractRepo
from src.api.web.tariffication.application.repositories.nomenclatures import NomenclaturesForReadAbstractRepo
from src.api.web.tariffication.application.repositories.railway_stations import RailwayStationsForReadAbstractRepo
from src.api.web.tariffication.application.repositories.regions import RegionsForReadAbstractRepo
from src.api.web.tariffication.application.repositories.vehicle_types import (
    VehicleTypesForReadAbstractRepo,
)


class TarifficationForReadAbstractRepo(
    RailwayStationsForReadAbstractRepo,
    NomenclaturesForReadAbstractRepo,
    GeographicRulesForReadAbstractRepo,
    VehicleTypesForReadAbstractRepo,
    RegionsForReadAbstractRepo,
    ABC,
):
    """Композиция абстрактных репозиториев конкретных модулей"""
