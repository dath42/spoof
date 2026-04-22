from src.shared_kernel.domain.exceptions import BaseDomainException


class PublicationException(RuntimeError):
    """Ошибка публикации сообщения"""


class DBConnectionException(RuntimeError):
    """Ошибка установки подключения к БД"""


class EmptySessionException(RuntimeError):
    """Ошибка, что отсутствует сессия"""


class MiddlewareException(BaseDomainException):
    """Ошибка middleware"""
