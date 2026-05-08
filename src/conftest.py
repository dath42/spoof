"""Pytest: отдельная тестовая БД, миграции, откат транзакции на тест, AsyncAlchemyConnection."""

from __future__ import annotations

import contextlib
import os
import uuid
from pathlib import Path
from typing import TYPE_CHECKING

import psycopg
import pytest
import pytest_asyncio
from click.testing import CliRunner
from sqlalchemy.engine.url import make_url
from sqlalchemy.ext.asyncio import AsyncSession

import src.config as cfg
from src.shared_kernel.adapters.db.cli import main
from src.shared_kernel.adapters.db.connection import AsyncAlchemyConnection
from src.shared_kernel.adapters.db.session import bound_session_context

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from _pytest.config import Config
    from _pytest.config.argparsing import Parser


_PROJECT_ROOT = Path(__file__).resolve().parents[1]

_STASH_EPHEMERAL_DB = pytest.StashKey[str]()
_STASH_ADMIN_CONNINFO = pytest.StashKey[str]()

INTEGRATION_MARKER_NAME = 'integration'
INTEGRATION_OPTION = f'--{INTEGRATION_MARKER_NAME}'


def _async_dsn_to_alembic_sync(async_dsn: str) -> str:
    if '+asyncpg' in async_dsn:
        return async_dsn.replace('postgresql+asyncpg', 'postgresql+psycopg', 1)
    return async_dsn


def _discover_migration_domains(project_root: Path) -> list[str]:
    domains: set[str] = set()
    for path in project_root.glob('src/*/adapters/db/alembic/versions/*.py'):
        if path.name.startswith('_'):
            continue
        domain = path.relative_to(project_root / 'src').parts[0]
        domains.add(domain)
    return sorted(domains)


def _run_domain_migrations(domain: str, sync_dsn: str, project_root: Path) -> None:
    runner = CliRunner()
    with contextlib.chdir(project_root):
        result = runner.invoke(
            main,
            [domain, 'upgrade', 'head'],
            env={**os.environ, 'DATABASE_DSN': sync_dsn},
            catch_exceptions=False,
        )
    if result.exit_code != 0:
        pytest.exit(f'alembic upgrade head не удался для домена {domain!r}:\n{result.output}', returncode=1)


def _provision_ephemeral_database(base_async_dsn: str) -> tuple[str, str, str, str]:
    parsed = make_url(base_async_dsn)
    new_db = f'logistics_pytest_{uuid.uuid4().hex[:16]}'
    async_dsn = parsed.set(database=new_db).render_as_string(hide_password=False)
    sync_dsn = _async_dsn_to_alembic_sync(async_dsn)
    admin_conninfo = parsed.set(database='postgres', drivername='postgresql').render_as_string(hide_password=False)
    with psycopg.connect(admin_conninfo, autocommit=True) as conn:
        conn.execute(f'CREATE DATABASE "{new_db}"')
    return async_dsn, sync_dsn, new_db, admin_conninfo


def _drop_ephemeral_database(admin_conninfo: str, db_name: str) -> None:
    with psycopg.connect(admin_conninfo, autocommit=True) as conn:
        conn.execute(
            'SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = %s AND pid <> pg_backend_pid()',
            (db_name,),
        )
        conn.execute(f'DROP DATABASE IF EXISTS "{db_name}"')


def pytest_configure(config: pytest.Config) -> None:
    test_override = os.environ.get('TEST_DATABASE_DSN', '').strip()
    ephemeral_db: str | None = None
    admin_conninfo: str | None = None

    if test_override:
        async_dsn = test_override
    else:
        async_dsn, _sync_unused, ephemeral_db, admin_conninfo = _provision_ephemeral_database(cfg.settings.db.dsn)

    os.environ['DATABASE_DSN'] = async_dsn
    sync_for_migrations = _async_dsn_to_alembic_sync(async_dsn)

    cfg.settings = cfg.Settings()

    for domain in _discover_migration_domains(_PROJECT_ROOT):
        _run_domain_migrations(domain, sync_for_migrations, _PROJECT_ROOT)

    if ephemeral_db is not None and admin_conninfo is not None:
        config.stash[_STASH_EPHEMERAL_DB] = ephemeral_db
        config.stash[_STASH_ADMIN_CONNINFO] = admin_conninfo


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    try:
        db_name = session.config.stash[_STASH_EPHEMERAL_DB]
        admin = session.config.stash[_STASH_ADMIN_CONNINFO]
    except KeyError:
        return
    _drop_ephemeral_database(admin, db_name)


@pytest.fixture(scope='session')
def project_root() -> Path:
    return _PROJECT_ROOT


@pytest_asyncio.fixture(scope='session', loop_scope='session')
async def db_connection() -> AsyncIterator[AsyncAlchemyConnection]:
    conn = AsyncAlchemyConnection(
        dsn=cfg.settings.db.dsn,
        connect_attempts=cfg.settings.db.connect_max_attempts,
        wait_min_s=cfg.settings.db.retry_wait_min_s,
        wait_max_s=cfg.settings.db.retry_wait_max_s,
        wait_multiplier=cfg.settings.db.retry_multiplier,
        pool_size=cfg.settings.db.pool_size,
        max_overflow=cfg.settings.db.max_overflow,
        pool_recycle=cfg.settings.db.pool_recycle,
        pool_pre_ping=cfg.settings.db.pool_pre_ping,
        pool_timeout=cfg.settings.db.pool_timeout,
        echo=cfg.settings.db.echo,
    )
    await conn.connect()
    try:
        yield conn
    finally:
        await conn.disconnect()


@pytest_asyncio.fixture(scope='function', loop_scope='session')
async def db_session(db_connection: AsyncAlchemyConnection) -> AsyncIterator[AsyncSession]:
    """Одна внешняя транзакция на соединение: в конце теста rollback.

    Фабрика сессий на время теста привязана к этому соединению с create_savepoint,
    чтобы AsyncAlchemyUnitOfWork и вложенные begin сессии (savepoint)
    работали как SAVEPOINT внутри внешней транзакции.

    Сессия кладётся в ContextVar через bound_session_context совместимо с кодом,
    который читает get_session().
    """
    async with db_connection.engine.connect() as connection:
        trans = await connection.begin()
        db_connection.bind_session_factory(connection)
        session = AsyncSession(
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode='create_savepoint',
        )
        try:
            async with bound_session_context(session):
                yield session
        finally:
            await session.close()
            db_connection.bind_session_factory(None)
            await trans.rollback()


@pytest_asyncio.fixture(scope='function', loop_scope='session')
async def db_session_in_active_transaction(db_session: AsyncSession) -> AsyncIterator[AsyncSession]:
    """Та же привязанная сессия с активной ORM-транзакцией для репозиториев на SessionManager."""
    async with db_session.begin():
        yield db_session


def pytest_addoption(parser: Parser):
    """Хук, добавляющий кастомные опции запуска тестов через командную строку."""
    parser.addoption(
        INTEGRATION_OPTION,
        action='store_true',
        default=False,
        help='Run only integration tests',
    )


def pytest_collection_modifyitems(config: Config, items: list[pytest.Item]):
    """
    Хук, который вызывается после того, как все тесты собраны, но до их запуска.
    Позволяет изменять или фильтровать список тестов.
    """
    integration_skip_marker = pytest.mark.skip(reason=f'Use {INTEGRATION_OPTION} option to run integration tests')
    unit_skip_marker = pytest.mark.skip(reason=f'Remove {INTEGRATION_OPTION} option to run unit tests')
    integration_tests_option_was_added: bool | None = config.getoption(INTEGRATION_OPTION)

    for item in items:
        item_is_located_in_integration_dir = _check_item_path_has_directory_name(item, INTEGRATION_MARKER_NAME)

        # Для интеграционных тестов пропускаем тесты, не расположенные в директориях с названием "integration"
        if integration_tests_option_was_added and item_is_located_in_integration_dir is False:
            item.add_marker(unit_skip_marker)

        # Для юнит-тестов тестов пропускаем тесты, расположенные в директориях с названием "integration"
        elif not integration_tests_option_was_added and item_is_located_in_integration_dir is True:
            item.add_marker(integration_skip_marker)


def _check_item_path_has_directory_name(item: pytest.Item, directory_name: str) -> bool | None:
    """Возвращает True, если в пути к файлу с тестами есть директория с указанным названием."""
    if item_path_attr := getattr(item, 'path', None):
        item_path = Path(item_path_attr)
        return directory_name in item_path.parts
