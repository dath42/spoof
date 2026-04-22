from typing import Any


class BaseDomainException(Exception):
    def __init__(self, message: str, code: str | None = None, details: dict[str, Any] | None = None):
        self.code = code
        self.details = details
        super().__init__(message)


class DomainException(BaseDomainException):
    """Ошибка доменного уровня"""


class AlreadyExistsException(DomainException):
    """Ошибка, что сущность уже существует"""


class NotFoundException(DomainException):
    """Ошибка, что сущность не существует"""


class InvalidDataException(DomainException):
    """Ошибка, что передана некорректная информация"""


class RepoException(DomainException):
    """Ошибка репозитория"""
