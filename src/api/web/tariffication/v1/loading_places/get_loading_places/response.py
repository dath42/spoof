from pydantic import Field

from src.api.web.tariffication.common_schemas import LoadingPlaceSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetLoadingPlacesResponse(OutputSchema):
    """Список мест погрузки"""

    loading_places: list[LoadingPlaceSchema] = Field(description='Список мест погрузки')
