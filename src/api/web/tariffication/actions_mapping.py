from src.api.web.tariffication.application.actions.get_additional_transport_expense.action import (
    GetAdditionalTransportExpenseAction,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expense.query import (
    GetAdditionalTransportExpenseQuery,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expenses.action import (
    GetAdditionalTransportExpensesAction,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expenses.query import (
    GetAdditionalTransportExpensesQuery,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expenses_parents.action import (
    GetAdditionalTransportExpensesParentsAction,
)
from src.api.web.tariffication.application.actions.get_additional_transport_expenses_parents.query import (
    GetAdditionalTransportExpensesParentsQuery,
)
from src.api.web.tariffication.application.actions.get_cartographic_polygon.action import GetCartographicPolygonAction
from src.api.web.tariffication.application.actions.get_cartographic_polygon.query import GetCartographicPolygonQuery
from src.api.web.tariffication.application.actions.get_cartographic_polygon_parents.action import (
    GetCartographicPolygonParentsAction,
)
from src.api.web.tariffication.application.actions.get_cartographic_polygon_parents.query import (
    GetCartographicPolygonParentsQuery,
)
from src.api.web.tariffication.application.actions.get_cartographic_polygons.action import GetCartographicPolygonsAction
from src.api.web.tariffication.application.actions.get_cartographic_polygons.query import GetCartographicPolygonsQuery
from src.api.web.tariffication.application.actions.get_checkpoints.action import GetCheckpointsAction
from src.api.web.tariffication.application.actions.get_checkpoints.query import GetCheckpointsQuery
from src.api.web.tariffication.application.actions.get_delivery_rate.action import GetDeliveryRateAction
from src.api.web.tariffication.application.actions.get_delivery_rate.query import GetDeliveryRateQuery
from src.api.web.tariffication.application.actions.get_delivery_rates.action import GetDeliveryRatesAction
from src.api.web.tariffication.application.actions.get_delivery_rates.query import GetDeliveryRatesQuery
from src.api.web.tariffication.application.actions.get_nomenclature_parents.action import GetNomenclatureParentsAction
from src.api.web.tariffication.application.actions.get_nomenclature_parents.query import GetNomenclatureParentsQuery
from src.api.web.tariffication.application.actions.get_nomenclatures.action import GetNomenclaturesAction
from src.api.web.tariffication.application.actions.get_nomenclatures.query import GetNomenclaturesQuery
from src.api.web.tariffication.application.actions.get_product_group.action import GetProductGroupAction
from src.api.web.tariffication.application.actions.get_product_group.query import GetProductGroupQuery
from src.api.web.tariffication.application.actions.get_product_group_parents.action import GetProductGroupParentsAction
from src.api.web.tariffication.application.actions.get_product_group_parents.query import GetProductGroupParentsQuery
from src.api.web.tariffication.application.actions.get_product_groups.action import GetProductGroupsAction
from src.api.web.tariffication.application.actions.get_product_groups.query import GetProductGroupsQuery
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
from src.api.web.tariffication.application.actions.get_regions.action import GetRegionsAction
from src.api.web.tariffication.application.actions.get_regions.query import GetRegionsQuery
from src.api.web.tariffication.application.actions.get_vehicle_types.action import GetVehicleTypesAction
from src.api.web.tariffication.application.actions.get_vehicle_types.query import GetVehicleTypesQuery
from src.api.web.tariffication.application.actions.suggest_direction_costs.action import SuggestDirectionCostsAction
from src.api.web.tariffication.application.actions.suggest_direction_costs.query import SuggestDirectionCostsQuery
from src.shared_kernel.application.abstract_action import AbstractQueryAction
from src.shared_kernel.application.query import Query


tariffication_actions_mapping: dict[type[Query], type[AbstractQueryAction]] = {
    GetRailwayStationsQuery: GetRailwayStationsAction,
    GetRailwayStationParentsQuery: GetRailwayStationParentsAction,
    GetNomenclatureParentsQuery: GetNomenclatureParentsAction,
    GetCartographicPolygonQuery: GetCartographicPolygonAction,
    GetVehicleTypesQuery: GetVehicleTypesAction,
    GetCartographicPolygonParentsQuery: GetCartographicPolygonParentsAction,
    GetProductGroupQuery: GetProductGroupAction,
    GetNomenclaturesQuery: GetNomenclaturesAction,
    GetRegionParentsQuery: GetRegionParentsAction,
    GetRegionsQuery: GetRegionsAction,
    GetAdditionalTransportExpensesParentsQuery: GetAdditionalTransportExpensesParentsAction,
    GetProductGroupsQuery: GetProductGroupsAction,
    GetCheckpointsQuery: GetCheckpointsAction,
    GetDeliveryRatesQuery: GetDeliveryRatesAction,
    GetDeliveryRateQuery: GetDeliveryRateAction,
    GetAdditionalTransportExpensesQuery: GetAdditionalTransportExpensesAction,
    GetAdditionalTransportExpenseQuery: GetAdditionalTransportExpenseAction,
    GetProductGroupParentsQuery: GetProductGroupParentsAction,
    GetCartographicPolygonsQuery: GetCartographicPolygonsAction,
    SuggestDirectionCostsQuery: SuggestDirectionCostsAction,
}
