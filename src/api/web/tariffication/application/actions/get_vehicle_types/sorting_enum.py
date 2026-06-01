from src.shared_kernel.adapters.enums import SortingEnum


class VehicleTypeSortingEnum(SortingEnum):
    ID = 'ID'
    NAME = 'NAME'
    BODY_TYPE = 'BODY_TYPE'
    VOLUME = 'VOLUME'
    LIFTING_CAPACITY = 'LIFTING_CAPACITY'
    IS_DELIVERY_ALLOWED = 'IS_DELIVERY_ALLOWED'
    IS_PICKUP_ALLOWED = 'IS_PICKUP_ALLOWED'
    IS_MANIPULATOR = 'IS_MANIPULATOR'
    LOAD_CAPACITY_TYPE = 'LOAD_CAPACITY_TYPE'
