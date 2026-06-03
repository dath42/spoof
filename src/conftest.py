"""Pytest: отдельная тестовая БД, миграции, откат транзакции на тест, AsyncAlchemyConnection."""

from __future__ import annotations

import contextlib
import os
import uuid
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING

import psycopg
import pytest
import pytest_asyncio
from click.testing import CliRunner
from sqlalchemy import event
from sqlalchemy.engine.url import make_url
from sqlalchemy.ext.asyncio import AsyncSession

import src.config as cfg
from src.shared_kernel.adapters.db.cli import discover_migration_domains, main
from src.shared_kernel.adapters.db.connection import AsyncAlchemyConnection
from src.shared_kernel.adapters.db.session import bound_session_context


if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, AsyncIterator, Callable

    from _pytest.config import Config
    from _pytest.config.argparsing import Parser
    from sqlalchemy.engine import Connection
    from sqlalchemy.ext.asyncio import AsyncConnection


_PROJECT_ROOT = Path(__file__).resolve().parents[1]

_STASH_EPHEMERAL_DB = pytest.StashKey[str]()
_STASH_ADMIN_CONNINFO = pytest.StashKey[str]()

INTEGRATION_TESTS_MARKER_NAME = 'integration'
INTEGRATION_TESTS_OPTION = f'--{INTEGRATION_TESTS_MARKER_NAME}'
INTEGRATION_TESTS_OPTION_SHORT = '-I'
UNIT_TESTS_MARKER_NAME = 'unit'
UNIT_TESTS_OPTION = f'--{UNIT_TESTS_MARKER_NAME}'
UNIT_TESTS_OPTION_SHORT = '-U'


def _async_dsn_to_alembic_sync(async_dsn: str) -> str:
    if '+asyncpg' in async_dsn:
        return async_dsn.replace('postgresql+asyncpg', 'postgresql+psycopg', 1)
    return async_dsn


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


def pytest_configure(config: Config) -> None:
    if _check_unit_tests_option_enabled(config=config) and not _check_both_tests_options_enabled(config=config):
        return

    test_db_name = os.environ.get('TEST_POSTGRES_DB', '').strip()
    ephemeral_db: str | None = None
    admin_conninfo: str | None = None

    if test_db_name:
        cfg.settings.db.db = test_db_name
        async_dsn = cfg.settings.db.dsn
    else:
        async_dsn, _, test_db_name, admin_conninfo = _provision_ephemeral_database(cfg.settings.db.dsn)
        cfg.settings.db.db = test_db_name
        ephemeral_db = test_db_name

    sync_for_migrations = _async_dsn_to_alembic_sync(async_dsn)

    for domain in discover_migration_domains(_PROJECT_ROOT):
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
        INTEGRATION_TESTS_OPTION,
        INTEGRATION_TESTS_OPTION_SHORT,
        action='store_true',
        default=False,
        help='Run only integration tests',
    )
    parser.addoption(
        UNIT_TESTS_OPTION,
        UNIT_TESTS_OPTION_SHORT,
        action='store_true',
        default=False,
        help='Run only unit tests',
    )


def pytest_collection_modifyitems(config: Config, items: list[pytest.Item]):
    """
    Хук, который вызывается после того, как все тесты собраны, но до их запуска.
    Позволяет изменять или фильтровать список тестов.
    """
    integration_tests_skip_marker = pytest.mark.skip(
        reason=(
            'Для запуска только интеграционных тестов используйте ключ '
            f'{INTEGRATION_TESTS_OPTION} или {INTEGRATION_TESTS_OPTION_SHORT}'
        ),
    )
    unit_tests_skip_marker = pytest.mark.skip(
        reason=(f'Для запуска только юнит-тестов используйте ключ {UNIT_TESTS_OPTION} или {UNIT_TESTS_OPTION_SHORT}'),
    )
    integration_tests_option_was_added = _check_integration_tests_option_enabled(config=config)
    unit_tests_option_was_added = _check_unit_tests_option_enabled(config=config)
    both_tests_options_were_added = _check_both_tests_options_enabled(config=config)

    # Если передали оба ключа сразу, то прогоняем все тесты, ничего не пропускаем
    if both_tests_options_were_added:
        return

    for item in items:
        item_is_located_in_integration_dir = _check_item_path_has_directory_name(
            item=item,
            directory_name=INTEGRATION_TESTS_MARKER_NAME,
        )
        item_is_located_in_unit_dir = _check_item_path_has_directory_name(
            item=item,
            directory_name=UNIT_TESTS_MARKER_NAME,
        )

        # Для интеграционных тестов пропускаем тесты, не расположенные в директориях с названием "integration"
        if integration_tests_option_was_added and item_is_located_in_integration_dir is False:
            item.add_marker(unit_tests_skip_marker)

        # Для юнит-тестов пропускаем тесты, не расположенные в директориях с названием "unit"
        elif unit_tests_option_was_added and item_is_located_in_unit_dir is False:
            item.add_marker(integration_tests_skip_marker)


def _check_item_path_has_directory_name(item: pytest.Item, directory_name: str) -> bool | None:
    """Возвращает True, если в пути к файлу с тестами есть директория с указанным названием."""
    if item_path_attr := getattr(item, 'path', None):
        item_path = Path(item_path_attr)
        return directory_name in item_path.parts


def _check_integration_tests_option_enabled(config: Config) -> bool:
    return bool(config.getoption(INTEGRATION_TESTS_OPTION) or config.getoption(INTEGRATION_TESTS_OPTION_SHORT))


def _check_unit_tests_option_enabled(config: Config) -> bool:
    return bool(config.getoption(UNIT_TESTS_OPTION) or config.getoption(UNIT_TESTS_OPTION_SHORT))


def _check_both_tests_options_enabled(config: Config) -> bool:
    return all(
        [
            _check_integration_tests_option_enabled(config=config),
            _check_unit_tests_option_enabled(config=config),
        ]
    )


@dataclass
class QueriesCollector:
    count: int = 0
    statements: list[str] = field(default_factory=list)


class QueriesNumberAssertionModeEnum(StrEnum):
    EXACT = 'exact'
    MAX = 'max'


@contextlib.asynccontextmanager
async def _queries_count_context(
    session: AsyncSession,
    expected_queries_number: int,
    assertion_mode: QueriesNumberAssertionModeEnum,
) -> AsyncGenerator[None]:
    """
    Подсчитывает количество отправленных в БД SQL-запросов. Сохраняет список запросов.
    Проверяет соответствие количества зарегистрированных запросов ожидаемому.
    """
    queries_collector = QueriesCollector()

    # Получаем из текущей сессии объект синхронного соединения (через него происходит взаимодействие с DBAPI)
    async_conn: AsyncConnection = await session.connection()
    sync_conn: Connection | None = async_conn.sync_connection
    if sync_conn is None:
        raise RuntimeError('У _assert_queries нет синхронного соединения (sync_connection is None)')

    def _before_cursor_execute_callback(
        conn: Connection,
        cursor,
        statement: str,
        parameters,
        context,
        executemany,
    ) -> None:
        if conn is not sync_conn:
            return

        queries_collector.count += 1
        queries_collector.statements.append(statement.strip())

    event.listen(sync_conn, 'before_cursor_execute', _before_cursor_execute_callback)
    try:
        yield
    finally:
        # отключаем event listener, чтобы последующие запросы не попадали в счетчик:
        event.remove(sync_conn, 'before_cursor_execute', _before_cursor_execute_callback)

    match assertion_mode:
        case QueriesNumberAssertionModeEnum.EXACT:
            _check_exact_queries_number(expected_queries_number, queries_collector)
        case QueriesNumberAssertionModeEnum.MAX:
            _check_max_queries_number(expected_queries_number, queries_collector)


def _check_exact_queries_number(expected_queries_number: int, queries_collector: QueriesCollector) -> None:
    if queries_collector.count != expected_queries_number:
        captured_queries = '\n---\n'.join(queries_collector.statements) if queries_collector.statements else '---'
        raise AssertionError(
            f'Ожидалось {expected_queries_number} SQL-запросов, но фактически выполнено {queries_collector.count}.'
            f'\nСписок зарегистрированных SQL-запросов:\n\n{captured_queries}'
        )


def _check_max_queries_number(expected_queries_number: int, queries_collector: QueriesCollector) -> None:
    if queries_collector.count > expected_queries_number:
        captured_queries = '\n---\n'.join(queries_collector.statements) if queries_collector.statements else '---'
        raise AssertionError(
            f'Ожидалось не более {expected_queries_number} SQL-запросов, '
            f'но фактически выполнено {queries_collector.count}.'
            f'\nСписок зарегистрированных SQL-запросов:\n\n{captured_queries}'
        )


@pytest.fixture
def assert_num_queries(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[int], contextlib.AbstractAsyncContextManager[None]]:
    def _factory(num: int) -> contextlib.AbstractAsyncContextManager[None]:
        return _queries_count_context(
            session=db_session_in_active_transaction,
            expected_queries_number=num,
            assertion_mode=QueriesNumberAssertionModeEnum.EXACT,
        )

    return _factory


@pytest.fixture
def assert_max_num_queries(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[int], contextlib.AbstractAsyncContextManager[None]]:
    def _factory(num: int) -> contextlib.AbstractAsyncContextManager[None]:
        return _queries_count_context(
            session=db_session_in_active_transaction,
            expected_queries_number=num,
            assertion_mode=QueriesNumberAssertionModeEnum.MAX,
        )

    return _factory
