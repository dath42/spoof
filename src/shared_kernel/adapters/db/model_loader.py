from __future__ import annotations

import importlib
import pkgutil


def import_submodules(models_package_name: str) -> None:
    """Импортирует все прямые подмодули пакета (не вложенные пакеты).

    Ожидается пакет, содержащий модули моделей; при импорте классы регистрируются на общем ``Base``.
    ``models_package_name`` — полное имя пакета, например ``src.tariffication.adapters.db.models``.
    """
    models_pkg = importlib.import_module(models_package_name)
    path = getattr(models_pkg, '__path__', None)
    if path is None:
        msg = f'{models_package_name!r} не является пакетом'
        raise TypeError(msg)

    for info in pkgutil.iter_modules(path):
        if info.ispkg:
            continue
        importlib.import_module(f'{models_package_name}.{info.name}')
