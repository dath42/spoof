from __future__ import annotations

import orjson
from sqlalchemy import text
from sqlalchemy.exc import DisconnectionError, OperationalError
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from tenacity import AsyncRetrying, retry_if_exception_type, stop_after_attempt, wait_exponential

from src.shared_kernel.application.exceptions.db import DBConnectionException


def _orjson_serializer(obj) -> str:
    return orjson.dumps(obj, option=orjson.OPT_NAIVE_UTC).decode('utf-8')


class AsyncAlchemyConnection:
    def __init__(
        self,
        dsn: str,
        connect_attempts: int,
        wait_min_s: float,
        wait_max_s: float,
        wait_multiplier: float,
        pool_size: int,
        max_overflow: int,
        pool_recycle: int,
        pool_pre_ping: bool,
        pool_timeout: float,
        echo: bool,
    ) -> None:
        self._dsn = dsn
        self._connect_attempts = connect_attempts
        self._wait_min_s = wait_min_s
        self._wait_max_s = wait_max_s
        self._wait_multiplier = wait_multiplier
        self._pool_size = pool_size
        self._max_overflow = max_overflow
        self._pool_recycle = pool_recycle
        self._pool_pre_ping = pool_pre_ping
        self._pool_timeout = pool_timeout
        self._echo = echo
        self._engine: AsyncEngine | None = None
        self._session_factory: async_sessionmaker[AsyncSession] | None = None

    async def connect(self) -> None:
        async for attempt in AsyncRetrying(
            stop=stop_after_attempt(self._connect_attempts),
            wait=wait_exponential(multiplier=self._wait_multiplier, min=self._wait_min_s, max=self._wait_max_s),
            retry=retry_if_exception_type(
                exception_types=(
                    OperationalError,
                    DisconnectionError,
                    OSError,
                    ConnectionError,
                    TimeoutError,
                ),
            ),
            reraise=True,
        ):
            with attempt:
                engine = create_async_engine(
                    self._dsn,
                    pool_size=self._pool_size,
                    max_overflow=self._max_overflow,
                    pool_recycle=self._pool_recycle,
                    pool_pre_ping=self._pool_pre_ping,
                    pool_timeout=self._pool_timeout,
                    echo=self._echo,
                    json_serializer=_orjson_serializer,
                    json_deserializer=orjson.loads,
                )
                try:
                    async with engine.connect() as conn:
                        await conn.execute(text('SELECT 1'))
                except BaseException:
                    await engine.dispose()
                    raise
                self._engine = engine
                self._session_factory = async_sessionmaker(
                    bind=engine,
                    class_=AsyncSession,
                    expire_on_commit=False,
                )

    async def disconnect(self) -> None:
        if self._engine is not None:
            await self._engine.dispose()
        self._engine = None
        self._session_factory = None

    @property
    def engine(self) -> AsyncEngine:
        if self._engine is None:
            raise DBConnectionException()
        return self._engine

    def bind_session_factory(self, bind: AsyncEngine | AsyncConnection | None) -> None:
        if self._engine is None:
            raise DBConnectionException()
        if bind is None:
            self._session_factory = async_sessionmaker(
                bind=self._engine,
                class_=AsyncSession,
                expire_on_commit=False,
            )
            return
        self._session_factory = async_sessionmaker(
            bind=bind,
            class_=AsyncSession,
            expire_on_commit=False,
            join_transaction_mode='create_savepoint',
        )

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        if self._session_factory is None:
            raise DBConnectionException()
        return self._session_factory
