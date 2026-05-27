from __future__ import annotations

from typing import TYPE_CHECKING, Any


if TYPE_CHECKING:
    from src.shared_kernel.adapters.admin.base import AdminModelView
    from src.shared_kernel.adapters.db.model_base import Base as ORMModelBase


class AdminModelViewRegistry:
    def __init__(self) -> None:
        self._by_model: dict[type[ORMModelBase], AdminModelView] = {}
        self._by_identity: dict[str, AdminModelView] = {}
        self._by_table: dict[Any, AdminModelView] = {}

    def register(self, view: AdminModelView) -> None:
        self._by_model[view.model] = view
        self._by_identity[view.identity] = view
        self._by_table[view.model.__table__] = view

    def get_by_model(self, model: type[ORMModelBase]) -> AdminModelView | None:
        return self._by_model.get(model)

    def get_by_identity(self, identity: str) -> AdminModelView | None:
        return self._by_identity.get(identity)

    def get_by_table(self, table: Any) -> AdminModelView | None:
        return self._by_table.get(table)


admin_model_view_registry = AdminModelViewRegistry()
