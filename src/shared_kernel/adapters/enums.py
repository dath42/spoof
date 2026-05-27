from __future__ import annotations

from enum import StrEnum
from typing import TYPE_CHECKING, Any


if TYPE_CHECKING:
    from pydantic import GetJsonSchemaHandler


class LabeledStrEnum(StrEnum):
    """Str Enum с человеко-читаемым полем label."""

    def __new__(cls, value: str, label: str):
        obj = str.__new__(cls, value)
        obj._value_ = value
        obj.label = label
        return obj

    @classmethod
    def get_item_by_label(cls, label: str, default: LabeledStrEnum | None = None) -> LabeledStrEnum | None:
        for member in cls:
            if member.label == label:
                return member
        return default

    @classmethod
    def __get_pydantic_json_schema__(
        cls,
        core_schema: Any,
        handler: GetJsonSchemaHandler,
    ) -> dict[str, Any]:
        json_schema = handler(core_schema)
        json_schema = handler.resolve_ref_schema(json_schema)
        labels_desc = ', '.join(f'`{e.value}` — {e.label}' for e in cls)
        desc = json_schema.get('description', '')
        json_schema['description'] = f'{desc}\n\nЗначения: {labels_desc}'.strip() if desc else labels_desc
        return json_schema
