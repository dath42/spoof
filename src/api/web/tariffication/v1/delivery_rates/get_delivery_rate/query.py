from pydantic import Field

from src.api.web.tariffication.application.actions.get_delivery_rate.query import GetDeliveryRateQuery
from src.shared_kernel.adapters.schemas.base import InputQuery


class GetDeliveryRateWebInputQuery(InputQuery):
    id: int = Field(description='ID сущности', json_schema_extra={'example': 123}, gt=0)

    def to_query(self) -> GetDeliveryRateQuery:
        return GetDeliveryRateQuery(id=self.id)
