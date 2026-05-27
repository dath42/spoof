from __future__ import annotations

from enum import Enum, EnumMeta, StrEnum
from typing import TYPE_CHECKING, Any

from pydantic import GetCoreSchemaHandler
from pydantic_core import CoreSchema, PydanticCustomError, core_schema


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


class SortingModifiersEnum(StrEnum):
    ASC = '_ASC'  # Сортировка по возрастанию
    DESC = '_DESC'  # Сортировка по убыванию
    NULLS_FIRST = '_NULLS_FIRST'  # Значения NULL в начале
    NULLS_LAST = '_NULLS_LAST'  # Значения NULL в конце
    ASC_NULLS_FIRST = '_ASC_NULLS_FIRST'  # Сортировка по возрастанию + значения NULL в начале
    ASC_NULLS_LAST = '_ASC_NULLS_LAST'  # Сортировка по возрастанию + значения NULL в конце
    DESC_NULLS_FIRST = '_DESC_NULLS_FIRST'  # Сортировка по убыванию + значения NULL в начале
    DESC_NULLS_LAST = '_DESC_NULLS_LAST'  # Сортировка по убыванию + значения NULL в конце


class SortingEnumMeta(EnumMeta):
    """
    Метакласс Enum для списка полей сортировки.
    Для каждого из объявленных членов Enum добавляет 8 новых членов с разными параметрами сортировки.
    Паттерн значений новых членов - ORIGINAL_FIELD_VALUE{_ASC|_DESC}{_NULLS_FIRST|_NULLS_LAST}.
    Пример:
        - SORT_FIELD_DESC - поле SORT_FIELD c указанием сортировки по убыванию.
        - SORT_FIELD_NULLS_FIRST - поле SORT_FIELD c указанием положения пустых значений в начале.
        - SORT_FIELD_DESC_NULLS_LAST- поле SORT_FIELD c указанием сортировки по убыванию и
        указанием положения пустых значений в конце.
    """

    def __new__(metacls, cls, bases, classdict):
        new_members = {}

        for member_name in classdict._member_names:
            member_value = classdict[member_name]

            if not isinstance(member_value, str):
                raise TypeError(f'Значения {cls} должны быть строками.')

            new_members[f'{member_name}{SortingModifiersEnum.ASC.value}'] = (
                f'{member_value}{SortingModifiersEnum.ASC.value}',
                member_value,
                False,
                None,
            )
            new_members[f'{member_name}{SortingModifiersEnum.DESC.value}'] = (
                f'{member_value}{SortingModifiersEnum.DESC.value}',
                member_value,
                True,
                None,
            )
            new_members[f'{member_name}{SortingModifiersEnum.NULLS_FIRST.value}'] = (
                f'{member_value}{SortingModifiersEnum.NULLS_FIRST.value}',
                member_value,
                None,
                False,
            )
            new_members[f'{member_name}{SortingModifiersEnum.NULLS_LAST.value}'] = (
                f'{member_value}{SortingModifiersEnum.NULLS_LAST.value}',
                member_value,
                None,
                True,
            )
            new_members[f'{member_name}{SortingModifiersEnum.ASC_NULLS_FIRST.value}'] = (
                f'{member_value}{SortingModifiersEnum.ASC_NULLS_FIRST.value}',
                member_value,
                False,
                False,
            )
            new_members[f'{member_name}{SortingModifiersEnum.ASC_NULLS_LAST.value}'] = (
                f'{member_value}{SortingModifiersEnum.ASC_NULLS_LAST.value}',
                member_value,
                False,
                True,
            )
            new_members[f'{member_name}{SortingModifiersEnum.DESC_NULLS_FIRST.value}'] = (
                f'{member_value}{SortingModifiersEnum.DESC_NULLS_FIRST.value}',
                member_value,
                True,
                False,
            )
            new_members[f'{member_name}{SortingModifiersEnum.DESC_NULLS_LAST.value}'] = (
                f'{member_value}{SortingModifiersEnum.DESC_NULLS_LAST.value}',
                member_value,
                True,
                True,
            )

        for new_member_name, new_member_value in new_members.items():
            classdict[new_member_name] = new_member_value

        return super().__new__(metacls, cls, bases, classdict)


class SortingEnum(Enum, metaclass=SortingEnumMeta):
    """
    Базовый класс Enum для списка полей сортировки.
    Имеет дополнительные поля, содержащие параметры сортировки:
        - is_descending - Указание направления сортировки;
        - nulls_last - Указание положения пустых значений;
        - original_value - Изначальное значение члена Enum, на основе которого создан этот член.
    """

    def __new__(
        cls,
        value: str,
        original_value: str | None = None,
        is_descending: bool | None = None,
        nulls_last: bool | None = None,
    ):
        obj = object.__new__(cls)
        obj._value_ = value
        obj.original_value = original_value
        if not obj.original_value:
            obj.original_value = value
        obj.is_descending = is_descending
        obj.nulls_last = nulls_last
        return obj

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: GetCoreSchemaHandler) -> CoreSchema:
        """
        Хук Pydantic, задающий порядок парсинга SortingEnum и его наследников из входных данных:
            - сначала входящие данные проверяются как str;
            - затем эта строка передается в метод класса `validate`;
            - возвращается найденный член enum.
        """
        return core_schema.no_info_after_validator_function(cls.validate, handler(str))

    @classmethod
    def validate(cls, v: str) -> SortingEnum:
        try:
            enum_v = cls[v]
        except KeyError as err:
            raise PydanticCustomError(
                'Enum',
                'Недопустимый элемент enum-класса',
                {'Допустимые значения': ', '.join(cls.__members__)},
            ) from err
        return enum_v
