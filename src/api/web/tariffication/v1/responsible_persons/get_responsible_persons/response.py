from pydantic import Field

from src.api.web.tariffication.common_schemas import ResponsiblePersonSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetResponsiblePersonsResponse(OutputSchema):
    """Ответ запроса списка ответственных лиц"""

    responsible_persons: list[ResponsiblePersonSchema] = Field(description='Список ответственных лиц')
