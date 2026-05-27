from __future__ import annotations

import importlib
import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from alembic.runtime.environment import IncludeNameFn
from sqlalchemy import engine_from_config, pool

from src.shared_kernel.adapters.db.regex import DOMAIN_RE


if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)

# src/shared_kernel/adapters/db/alembic/env.py -> parents[5] = корень репозитория
_PROJECT_ROOT = Path(__file__).resolve().parents[5]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))


def _require_domain() -> str:
    args = context.get_x_argument(as_dictionary=True)
    raw = (args.get('domain') or '').strip()
    if not raw:
        print(
            'Укажите домен: alembic -x domain=<имя> <команда> …\n'
            'Или: migration-tool <имя> <команда> …\n'
            'Пример: alembic -x domain=tariffication upgrade head',
            file=sys.stderr,
        )
        raise SystemExit(2)
    if not DOMAIN_RE.match(raw):
        print(
            'Имя домена: только латиница в нижнем регистре, цифры и подчёркивание, начало с буквы.',
            file=sys.stderr,
        )
        raise SystemExit(2)
    return raw


def _sync_database_url() -> str:
    from src.config import settings

    return settings.db.sync_dsn


def _load_target_metadata(domain: str):
    module_name = f'src.{domain}.adapters.db.orm_metadata'
    try:
        db_module = importlib.import_module(module_name)
    except ImportError as exc:
        print(f'Не удалось импортировать {module_name}: {exc}', file=sys.stderr)
        raise SystemExit(1) from exc
    meta = getattr(db_module, 'metadata', None)
    if meta is None:
        print(f'В {module_name} должен быть атрибут metadata (sqlalchemy.MetaData).', file=sys.stderr)
        raise SystemExit(1)
    return meta


def _schema_name_filter(schema: str) -> IncludeNameFn:
    """Autogenerate: отражаем и сравниваем только указанную схему БД.

    Имя схемы совпадает с именем домена (см. ``{'schema': '<domain>'}`` в моделях).
    Для ``type_ == "schema"`` и ``name is None`` (default schema в Alembic)
    возвращаем False — схема по умолчанию в diff не попадает.
    """

    def _include_name(name, type_, _parent_names):
        if type_ == 'schema':
            return name == schema
        return True

    return _include_name


def run_migrations_offline() -> None:
    domain = _require_domain()
    target_metadata = _load_target_metadata(domain)
    versions_dir = _PROJECT_ROOT / 'src' / domain / 'adapters' / 'db' / 'alembic' / 'versions'
    versions_dir.mkdir(parents=True, exist_ok=True)

    url = _sync_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={'paramstyle': 'named'},
        version_table=f'alembic_version_{domain}',
        compare_type=True,
        include_schemas=True,
        include_name=_schema_name_filter(schema=domain),
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    domain = _require_domain()
    target_metadata = _load_target_metadata(domain)

    versions_dir = _PROJECT_ROOT / 'src' / domain / 'adapters' / 'db' / 'alembic' / 'versions'
    versions_dir.mkdir(parents=True, exist_ok=True)
    cfg = context.config
    cfg.set_main_option('sqlalchemy.url', _sync_database_url())

    connectable = engine_from_config(
        cfg.get_section(cfg.config_ini_section, {}),
        prefix='sqlalchemy.',
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            version_table=f'alembic_version_{domain}',
            compare_type=True,
            include_schemas=True,
            include_name=_schema_name_filter(schema=domain),
        )

        with context.begin_transaction():
            context.run_migrations()


if getattr(context, 'config', None) is not None:
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()
