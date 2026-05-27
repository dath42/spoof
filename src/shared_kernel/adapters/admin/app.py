from __future__ import annotations

from importlib import import_module
from inspect import getmembers, isclass
from pkgutil import iter_modules
from typing import TYPE_CHECKING, Any

from sqladmin.application import Admin
from sqlalchemy import inspect as sa_inspect

from src.shared_kernel.adapters.admin.base import AdminModelView
from src.shared_kernel.adapters.admin.model_registry import admin_model_view_registry


if TYPE_CHECKING:
    from src.shared_kernel.adapters.db.model_base import Base as ORMModelBase


class AdminApplication(Admin):
    def register_domain(self, domain: str) -> None:
        model_views_package_path = f'src.{domain}.adapters.admin.views'
        try:
            model_views_package = import_module(model_views_package_path)
        except ModuleNotFoundError as exc:
            raise ModuleNotFoundError(f'В {domain}.adapters нет пакета admin') from exc

        model_view_instances = []
        for module_info in iter_modules(model_views_package.__path__):
            if module_info.ispkg:
                continue

            model_views_module = import_module(f'{model_views_package_path}.{module_info.name}')
            for _, model_view_class in getmembers(model_views_module, self._admin_model_view_predicate):
                model_view_class.category = domain.capitalize()
                self.add_model_view(model_view_class)
                model_view_instance: AdminModelView = self._views[-1]
                admin_model_view_registry.register(model_view_instance)
                model_view_instances.append(model_view_instance)

        for model_view_instance in model_view_instances:
            self._init_raw_id_loaders(model_view_instance)

    def _init_raw_id_loaders(self, model_view: AdminModelView) -> None:
        for field_name in model_view.form_raw_id_remote_models:
            remote_model = self._resolve_remote_model_admin(model_view.model, field_name)
            model_view.form_raw_id_remote_models[field_name] = remote_model

    @staticmethod
    def _admin_model_view_predicate(item: Any) -> bool:
        return isclass(item) and issubclass(item, AdminModelView) and hasattr(item, 'model')

    @staticmethod
    def _resolve_remote_model_admin(model: type[ORMModelBase], field_name: str) -> AdminModelView | None:
        mapper = sa_inspect(model)

        for relation in mapper.relationships:
            local_col_names = {column.name for column in relation.local_columns}
            if field_name in local_col_names:
                return admin_model_view_registry.get_by_model(relation.mapper.class_)

        column = mapper.columns.get(field_name)
        if column is None or not column.foreign_keys:
            return None

        fk = next(iter(column.foreign_keys))
        return admin_model_view_registry.get_by_table(fk.column.table)
