from src.api.web.tariffication.application.actions.get_geographic_rule.action import GetGeographicRuleAction
from src.api.web.tariffication.application.actions.get_geographic_rule.query import GetGeographicRuleQuery
from src.api.web.tariffication.application.actions.get_geographic_rule_parents.action import (
    GetGeographicRuleParentsAction,
)
from src.api.web.tariffication.application.actions.get_geographic_rule_parents.query import (
    GetGeographicRuleParentsQuery,
)
from src.api.web.tariffication.application.actions.get_nomenclature_parents.action import GetNomenclatureParentsAction
from src.api.web.tariffication.application.actions.get_nomenclature_parents.query import GetNomenclatureParentsQuery
from src.api.web.tariffication.application.actions.get_nomenclatures.action import GetNomenclaturesAction
from src.api.web.tariffication.application.actions.get_nomenclatures.query import GetNomenclaturesQuery
from src.api.web.tariffication.application.actions.get_product_group.action import GetProductGroupAction
from src.api.web.tariffication.application.actions.get_product_group.query import GetProductGroupQuery
from src.api.web.tariffication.application.actions.get_railway_station_parents.action import (
    GetRailwayStationParentsAction,
)
from src.api.web.tariffication.application.actions.get_railway_station_parents.query import (
    GetRailwayStationParentsQuery,
)
from src.api.web.tariffication.application.actions.get_railway_stations.action import GetRailwayStationsAction
from src.api.web.tariffication.application.actions.get_railway_stations.query import GetRailwayStationsQuery
from src.api.web.tariffication.application.actions.get_region_parents.action import GetRegionParentsAction
from src.api.web.tariffication.application.actions.get_region_parents.query import GetRegionParentsQuery
from src.api.web.tariffication.application.actions.get_vehicle_types.action import GetVehicleTypesAction
from src.api.web.tariffication.application.actions.get_vehicle_types.query import GetVehicleTypesQuery
from src.shared_kernel.application.abstract_action import AbstractQueryAction
from src.shared_kernel.application.query import Query


tariffication_actions_mapping: dict[type[Query], type[AbstractQueryAction]] = {
    GetRailwayStationsQuery: GetRailwayStationsAction,
    GetRailwayStationParentsQuery: GetRailwayStationParentsAction,
    GetNomenclatureParentsQuery: GetNomenclatureParentsAction,
    GetGeographicRuleQuery: GetGeographicRuleAction,
    GetVehicleTypesQuery: GetVehicleTypesAction,
    GetGeographicRuleParentsQuery: GetGeographicRuleParentsAction,
    GetProductGroupQuery: GetProductGroupAction,
    GetNomenclaturesQuery: GetNomenclaturesAction,
    GetRegionParentsQuery: GetRegionParentsAction,
}
