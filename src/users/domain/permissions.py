from __future__ import annotations

from typing import Any, get_type_hints


class PermissionPathMember(str):
    def __new__(cls, name: str, value: str) -> PermissionPathMember:
        return super().__new__(cls, value)

    def __init__(self, name: str, value: str) -> None:
        self.name = name

    def __repr__(self) -> str:
        return f'{type(self).__name__}({str(self)!r})'


class PermissionPathNode:
    def __init__(self, parts: tuple[str, ...], schema: type) -> None:
        self._parts = parts
        self._schema = schema

    def __getattr__(self, name: str) -> Any:
        children: dict[str, type] = getattr(self._schema, '_path_children', {})
        if name in children:
            child_schema = children[name]
            return PermissionPathNode((*self._parts, name), child_schema)
        members: dict[str, str] = getattr(self._schema, '_path_members', {})
        if name in members:
            raw = members[name]
            segment = raw.lower() if isinstance(raw, str) else name.lower()
            return PermissionPathMember(name, '.'.join((*self._parts, segment)))
        raise AttributeError(f'{type(self).__name__} has no attribute {name!r}')

    def __repr__(self) -> str:
        return f'{".".join(self._parts)}'

    def all_paths(self) -> list[str]:
        return sorted(self._schema._collect_paths(self._parts))


class PermissionRootDescriptor:
    def __init__(self, segment: str, schema: type) -> None:
        self.segment = segment
        self.schema = schema

    def __get__(self, obj: Any, owner: type | None = None) -> PermissionPathNode:
        return PermissionPathNode((self.segment,), self.schema)


class PermissionEnumMeta(type):
    def __new__(
        mcls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any],
        **kwargs: Any,
    ) -> type:
        annotation_names = set(namespace.get('__annotations__', {}))

        members: dict[str, str] = {}
        for key, val in namespace.items():
            if key.startswith('_') or key in annotation_names:
                continue
            if isinstance(val, str):
                members[key] = val

        cls = super().__new__(mcls, name, bases, namespace)

        try:
            hints = get_type_hints(cls)
        except NameError as exc:
            raise TypeError(f'Не удалось получить аннотации типов для {name!r}: {exc}') from exc

        children: dict[str, type] = {}
        for attr_name, attr_type in hints.items():
            if isinstance(attr_type, type) and issubclass(attr_type, PermissionEnum):
                children[attr_name] = attr_type

        cls._path_children = children
        cls._path_members = members
        for attr_name, child_schema in children.items():
            setattr(cls, attr_name, PermissionRootDescriptor(attr_name, child_schema))
        return cls


class PermissionEnum(metaclass=PermissionEnumMeta):
    @classmethod
    def all_paths(cls) -> list[str]:
        return sorted(cls._collect_paths(()))

    @classmethod
    def _collect_paths(cls, prefix: tuple[str, ...]) -> list[str]:
        """Рекурсивный обход: листья — строки, иначе — вложенные PathEnum."""
        if cls._path_members:
            return ['.'.join((*prefix, raw.lower())) for raw in cls._path_members.values()]
        paths: list[str] = []
        for segment, child_schema in cls._path_children.items():
            paths.extend(child_schema._collect_paths((*prefix, segment)))
        return paths


class ActionEnum(PermissionEnum):
    rw = 'rw'
    ro = 'ro'


class TarifficationPermissions(PermissionEnum):
    product_groups: ActionEnum
    additional_transport_expense: ActionEnum
    cartographic_polygons: ActionEnum
    extra_services_use_conditions: ActionEnum
    delivery_rates: ActionEnum
    extra_services_rates: ActionEnum
    tariffs_report: ActionEnum


class AdminPermissions(PermissionEnum):
    users: ActionEnum
    system_settings: ActionEnum


class PermissionDomainEnum(PermissionEnum):
    tariffication: TarifficationPermissions
    admin: AdminPermissions
