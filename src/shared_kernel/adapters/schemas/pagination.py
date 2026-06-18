from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema


MAX_PAGE_SIZE = 100


class PaginationSchema(BaseSchema):
    """Схема для параметров пагинации"""

    page: int = Field(description='Страница', gt=0)
    size: int = Field(description='Размер страницы', gt=0)
