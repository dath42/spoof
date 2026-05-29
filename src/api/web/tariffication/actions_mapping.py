from src.api.web.tariffication.application.actions.get_railway_station_parents.action import (
    GetRailwayStationParentsAction,
)
from src.api.web.tariffication.application.actions.get_railway_station_parents.query import (
    GetRailwayStationParentsQuery,
)
from src.shared_kernel.application.abstract_action import AbstractQueryAction
from src.shared_kernel.application.query import Query


tariffication_actions_mapping: dict[type[Query], type[AbstractQueryAction]] = {
    GetRailwayStationParentsQuery: GetRailwayStationParentsAction,
}
