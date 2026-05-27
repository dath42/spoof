from __future__ import annotations

import types
from collections.abc import Callable, Sequence
from enum import Enum
from typing import TYPE_CHECKING, Any, ClassVar, Union, get_args, get_origin, get_type_hints

from sqladmin.forms import get_model_form
from sqladmin.models import ModelView, ModelViewMeta
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.orm import InstrumentedAttribute, Mapped
from wtforms import Form, SelectField

from src.shared_kernel.adapters.admin.fields import RawIDSelectField


if TYPE_CHECKING:
    from src.shared_kernel.adapters.db.model_base import Base as ORMModelBase


MODEL_ATTR = str | InstrumentedAttribute


class AdminModelViewMeta(ModelViewMeta):
    def __new__(mcs, name: str, bases: tuple, attrs: dict, **kwargs: Any):
        mcs._propagate_names_from_bases(bases=bases, attrs=attrs)

        cls = super().__new__(mcs, name, bases, attrs, **kwargs)

        if model := kwargs.get('model'):
            model_inspection = sa_inspect(model)

            mcs._override_fields_settings(cls, model_inspection=model_inspection)
            mcs._override_enum_fields_settings(cls, model=model, model_inspection=model_inspection)
            mcs._override_raw_id_fields_settings(cls, model_inspection=model_inspection)

        return cls

    @classmethod
    def _propagate_names_from_bases(mcs, bases: tuple, attrs: dict):
        # Ищем в обратном порядке, так как правый родитель считается самым актуальным
        for base in reversed(bases):
            if 'name' in base.__dict__:
                attrs.setdefault('name', base.__dict__['name'])
            if 'name_plural' in base.__dict__:
                attrs.setdefault('name_plural', base.__dict__['name_plural'])

    @classmethod
    def _get_enum_type(mcs, type_hint: Any) -> type[Enum] | None:
        if type_hint is None:
            return None

        origin = get_origin(type_hint)
        if origin is Mapped:
            return mcs._get_enum_type(get_args(type_hint)[0])

        if origin in (Union, types.UnionType):
            for arg in get_args(type_hint):
                if arg is type(None):
                    continue
                enum_type = mcs._get_enum_type(arg)
                if enum_type is not None:
                    return enum_type
            return None

        if isinstance(type_hint, type) and issubclass(type_hint, Enum):
            return type_hint

        return None

    @staticmethod
    def _get_enum_choices(enum_type: type[Enum]) -> list[tuple[str, str]]:
        return [(member.value, member.name) for member in enum_type]

    @classmethod
    def _enum_value_coerce(mcs, enum_type: type[Enum]) -> Callable[[Any], str | None]:
        def coerce(value: Any) -> str | None:
            if value is None or value == '':
                return None
            if isinstance(value, enum_type):
                return value.value
            return str(value)

        return coerce

    @classmethod
    def _override_fields_settings(mcs, cls: type[AdminModelView], model_inspection: Any) -> None:
        is_custom_details_list = bool(cls.column_details_list)
        is_custom_form_list = bool(cls.form_columns)
        form_args = {name: dict(args) for name, args in cls.form_args.items()}
        form_widget_args = {name: dict(args) for name, args in cls.form_widget_args.items()}
        form_excluded_columns = list(cls.form_excluded_columns)
        details_excluded_columns = list(cls.column_details_exclude_list)

        for column in model_inspection.columns:
            field_name = column.key
            if not is_custom_form_list and column.primary_key:
                # Убираем все PK из формы редактирования
                form_excluded_columns.append(field_name)

        for relation in model_inspection.relationships:
            field_name = relation.key

            if not is_custom_details_list:
                if relation.uselist:
                    # Убираем из видимости на детальной странице все связи Один ко Многим
                    details_excluded_columns.append(field_name)
                elif relation.local_columns:
                    # Убираем из видимости на детальной странице все поля внешних ключей, оставляем только relationship
                    details_excluded_columns.extend(list(relation.local_columns))

            if not is_custom_form_list:
                # Убираем из видимости на форме редактирования все поля связанных записей,
                # оставляем только сами поля внешних ключей (чтоб не было лишних запросов)
                form_excluded_columns.append(field_name)

        cls.form_args = form_args
        cls.form_widget_args = form_widget_args
        cls.form_excluded_columns = form_excluded_columns
        cls.column_details_exclude_list = details_excluded_columns

    @classmethod
    def _override_enum_fields_settings(mcs, cls: type[AdminModelView], model: type, model_inspection: Any) -> None:
        type_hints = get_type_hints(model, include_extras=True)

        form_overrides = dict(cls.form_overrides)
        form_args = {name: dict(args) for name, args in cls.form_args.items()}

        for column in model_inspection.columns:
            field_name = column.key
            if field_name in form_overrides:
                continue

            if enum_type := mcs._get_enum_type(type_hints.get(field_name)):
                form_overrides[field_name] = SelectField
                new_field_args = {
                    **form_args.get(field_name, {}),
                    'choices': mcs._get_enum_choices(enum_type),
                    'coerce': mcs._enum_value_coerce(enum_type),
                }
                if column.nullable:
                    new_field_args['default'] = None

                form_args[field_name] = new_field_args

        cls.form_overrides = form_overrides
        cls.form_args = form_args

    @classmethod
    def _override_raw_id_fields_settings(mcs, cls: type[AdminModelView], model_inspection: Any) -> None:
        if not cls.use_raw_id_for_fk:
            return

        form_overrides = dict(cls.form_overrides)
        form_raw_id_remote_models = dict(getattr(cls, 'form_raw_id_remote_models', {}))

        for column in model_inspection.columns:
            field_name = column.key
            if field_name in form_overrides:
                continue
            if not column.foreign_keys:
                continue

            form_overrides[field_name] = RawIDSelectField
            form_raw_id_remote_models.setdefault(field_name, {})

        cls.form_overrides = form_overrides
        cls.form_raw_id_remote_models = form_raw_id_remote_models


class AdminModelView(ModelView, metaclass=AdminModelViewMeta):
    model: ClassVar[type[ORMModelBase]]
    form_include_pk: ClassVar[bool] = True
    use_raw_id_for_fk: ClassVar[bool] = True
    search_auto_submit: ClassVar[bool] = False

    # Из всех моделей по-умолчанию убираем время создания/обновления в форме редактирования
    form_excluded_columns: ClassVar[Sequence[MODEL_ATTR]] = ['created_at', 'updated_at']

    # Поле класса для хранения ссылок на связанные модели админки для поиска, не стоит менять вручную
    form_raw_id_remote_models: ClassVar[dict[str, AdminModelView | None]] = {}

    async def scaffold_form(self, rules: list[str] | None = None) -> type[Form]:
        if self.form is not None:
            return self.form

        form_args = {name: dict(args) for name, args in self.form_args.items()}

        for field_name, remote_model in self.form_raw_id_remote_models.items():
            field_args = form_args.setdefault(field_name, {})
            field_args['remote_model'] = remote_model

        form = await get_model_form(
            model=self.model,
            session_maker=self.session_maker,
            only=self._form_prop_names,
            column_labels=self._column_labels,
            form_args=form_args,
            form_widget_args=self.form_widget_args,
            form_class=self.form_base_class,
            form_overrides=self.form_overrides,
            form_ajax_refs=self._form_ajax_refs,
            form_include_pk=self.form_include_pk,
            form_converter=self.form_converter,
        )

        if rules:
            self._validate_form_class(rules, form)

        return form


class InboxEventAdminModelView(AdminModelView):
    name = 'Входящее событие домена'
    name_plural = 'Входящие события домена'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        'event',
        'source',
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        'id',
        'event',
        'status',
        'received_at',
    ]
    form_excluded_columns: ClassVar[Sequence[MODEL_ATTR]] = [
        'created_at',
        'updated_at',
        'received_at',
        'processed_at',
        'last_failed_at',
    ]


class OutboxEventAdminModelView(AdminModelView):
    name = 'Исходящее событие домена'
    name_plural = 'Исходящие события домена'
    column_searchable_list: ClassVar[Sequence[MODEL_ATTR]] = [
        'event',
        'source',
    ]
    column_list: ClassVar[Sequence[MODEL_ATTR]] = [
        'id',
        'event',
        'status',
        'published_at',
    ]
    form_excluded_columns: ClassVar[Sequence[MODEL_ATTR]] = [
        'created_at',
        'updated_at',
        'published_at',
        'last_failed_at',
    ]
