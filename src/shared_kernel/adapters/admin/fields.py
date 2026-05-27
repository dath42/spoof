from __future__ import annotations

from typing import TYPE_CHECKING, Any

from wtforms import fields

from src.shared_kernel.adapters.admin.widgets import RawIDSelectWidget


if TYPE_CHECKING:
    from src.shared_kernel.adapters.admin import AdminModelView


class RawIDSelectField(fields.IntegerField):
    """Поле внешнего ключа: целочисленный ID + кнопка выбора из списка связанной модели."""

    widget = RawIDSelectWidget()

    def __init__(
        self,
        remote_model: AdminModelView | None,
        label: str | None = None,
        validators: list | None = None,
        **kwargs: Any,
    ) -> None:
        self.remote_model = remote_model
        super().__init__(label, validators, **kwargs)
