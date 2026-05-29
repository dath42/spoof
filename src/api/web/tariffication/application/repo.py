from abc import ABC

from src.api.web.tariffication.application.repositories.nomenclatures import NomenclaturesForReadAbstractRepo
from src.api.web.tariffication.application.repositories.railway_stations import RailwayStationsForReadAbstractRepo


class TarifficationForReadAbstractRepo(
    RailwayStationsForReadAbstractRepo,
    NomenclaturesForReadAbstractRepo,
    ABC,
):
    """Композиция абстрактных репозиториев конкретных модулей"""
