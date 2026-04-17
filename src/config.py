from pydantic import AmqpDsn, BaseModel, Field, computed_field

from src.shared_kernel.adapters.config.base import BaseSettings


class AppSettings(BaseSettings):
    """Общие параметры приложения"""

    env: str = Field(default='dev', alias='CURRENT_ENV')
    debug: bool = Field(default=False, alias='DEBUG')


class APISettings(BaseSettings):
    """Параметры API"""

    name: str = Field(default='API ТН Логистика', alias='API_NAME')
    version: str = Field(default='v1', alias='API_VERSION')
    description: str = Field(default='REST API для работы с сервисом ТН Логистика', alias='API_DESCRIPTION')
    openapi_version: str = Field(default='3.1.0', alias='API_OPENAPI_VERSION')
    root_path: str = Field(default='/api', alias='API_ROOT_PATH')
    allow_origins: list[str] = Field(default=['*'], alias='API_ALLOW_ORIGINS')
    allow_methods: list[str] = Field(
        default=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
        alias='API_ALLOW_METHODS',
    )
    allow_headers: list[str] = Field(default=['*'], alias='API_ALLOW_HEADERS')
    allow_credentials: bool = Field(default=False, alias='API_ALLOW_CREDENTIALS')
    expose_headers: list[str] = Field(default=['content-disposition', 'date'], alias='API_EXPOSE_HEADERS')


class DatabaseSettings(BaseSettings):
    """Подключение к БД (DSN, пул SQLAlchemy, повторы при установке соединения)."""

    dsn: str = Field(default=..., alias='DATABASE_DSN')

    pool_size: int = Field(default=5, ge=1, alias='DATABASE_POOL_SIZE')
    max_overflow: int = Field(default=10, ge=0, alias='DATABASE_MAX_OVERFLOW')
    pool_recycle: int = Field(default=3600, ge=-1, alias='DATABASE_POOL_RECYCLE')
    pool_pre_ping: bool = Field(default=True, alias='DATABASE_POOL_PRE_PING')
    pool_timeout: float = Field(default=30.0, ge=0, alias='DATABASE_POOL_TIMEOUT')
    echo: bool = Field(default=False, alias='DATABASE_ECHO')

    connect_max_attempts: int = Field(default=5, ge=1, alias='DATABASE_RETRY_MAX_ATTEMPTS')
    retry_wait_min_s: float = Field(default=1.0, ge=0, alias='DATABASE_RETRY_INITIAL_DELAY')
    retry_wait_max_s: float = Field(default=30.0, ge=0, alias='DATABASE_RETRY_MAX_DELAY')
    retry_multiplier: float = Field(default=1.0, gt=0, alias='DATABASE_RETRY_MULTIPLIER')


class LoggingSettings(BaseSettings):
    """Параметры логирования (как в t12: длины фрагментов и усечение значений в JSON)."""

    max_rest_logging_value_length: int = Field(
        default=50,
        alias='MAX_REST_LOGGING_VALUE_LENGTH',
    )
    max_log_part_length: int = Field(
        default=100_000,
        alias='MAX_LOG_PART_LENGTH',
    )


class RabbitMQSettings(BaseSettings):
    """Брокер сообщений (как в t12: поля + собранный URL)."""

    user: str = Field(default='guest', alias='RABBITMQ_DEFAULT_USER')
    password: str = Field(default='guest', alias='RABBITMQ_DEFAULT_PASS')
    host: str = Field(default='127.0.0.1', alias='RABBITMQ_HOST')
    port: int = Field(default=5672, alias='RABBITMQ_PORT')

    @computed_field
    @property
    def url(self) -> AmqpDsn:
        return f'amqp://{self.user}:{self.password}@{self.host}:{self.port}/'


class Settings(BaseModel):
    app: AppSettings = AppSettings()
    api: APISettings = APISettings()
    db: DatabaseSettings = DatabaseSettings()
    logging: LoggingSettings = LoggingSettings()
    rmq: RabbitMQSettings = RabbitMQSettings()


settings = Settings()
