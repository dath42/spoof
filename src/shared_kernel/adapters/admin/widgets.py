from __future__ import annotations

from typing import TYPE_CHECKING

from markupsafe import Markup
from wtforms import widgets
from wtforms.widgets import html_params

from src.config import settings


if TYPE_CHECKING:
    from src.shared_kernel.adapters.admin.fields import RawIDSelectField


class RawIDSelectWidget(widgets.NumberInput):
    def __call__(self, field: RawIDSelectField, **kwargs) -> Markup:
        kwargs.setdefault('id', field.id)
        kwargs.setdefault('class', 'form-control')
        kwargs.setdefault('type', 'number')
        kwargs.setdefault('name', field.name)

        if field.data is not None and field.data != '':
            kwargs.setdefault('value', field.data)

        input_html = Markup(f'<input {html_params(**kwargs)}>')

        lookup_btn = Markup()
        if field.remote_model:
            parts = [
                segment.strip('/')
                for segment in [
                    settings.admin_site.admin_root_path,
                    settings.admin_site.admin_api_prefix,
                    field.remote_model.identity,
                    'list',
                ]
                if segment.strip('/')
            ]
            list_url = f'/{"/".join(parts)}'
            lookup_btn = Markup(
                '<a class="btn btn-secondary ms-2" href="{url}" target="raw_id_list" '
                'title="Открыть список">'
                '<i class="fa-solid fa-magnifying-glass"></i></a>'
            ).format(url=list_url)

        return Markup(f'<div class="d-flex align-items-center">{input_html}{lookup_btn}</div>')
