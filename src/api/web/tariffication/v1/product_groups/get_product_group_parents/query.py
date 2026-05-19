from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputQuery


class GetProductGroupParentsInputQuery(InputQuery):
    is_archived: bool | None = Field(description='Признак архивности', default=None)
