from typing import Any


class InternalException(Exception):
    """Внутренняя ошибка, которая является критической, но обрабатываемой.
    Вызывается в том случае, когда приложение не может продолжать работу, но мы можем обработать случай
    """

    def __init__(self, message: str, code: str | None = None, details: dict[str, Any] | None = None):
        self.code = code
        self.details = details
        super().__init__(message)


class DomainException(Exception):
    """Ошибка доменного уровня.
    Эта ошибка является базовой для всех ожидаемых ошибок. Данный тип ошибок относится к ожидаемым и не являются
    критическими
    """

    def __init__(self, message: str, code: str | None = None, details: dict[str, Any] | None = None):
        self.code = code
        self.details = details
        super().__init__(message)


class InvalidDataException(DomainException):
    """Ошибка, что передана некорректная информация"""


class RepoException(DomainException):
    """Ошибка репозитория.
    Вызывается в том случае, когда в репозитории происходит ожидаемая ошибка (не критическая).
    Например: нет ответа от сервиса, но приложение может работать без этого ответа дальше.
    """


class AlreadyExistsException(DomainException):
    """Ошибка, что сущность уже существует"""


class NotFoundException(DomainException):
    """Ошибка, что сущность не существует"""
