from pydantic import Field

from src.api.web.tariffication.common_schemas import LoadingPlaceSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetLoadingPlacesFilterResponse(OutputSchema):
    """Ответ запроса списка ответственных лиц"""

    loading_places: list[LoadingPlaceSchema] = Field(description='Список мест погрузки')
