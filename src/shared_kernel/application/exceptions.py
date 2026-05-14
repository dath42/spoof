from src.shared_kernel.domain.exceptions import DomainException, InvalidDataException


class ApplicationException(DomainException):
    """Ошибка уровня application"""


class InvalidCommandException(InvalidDataException):
    """Ошибка не правильной команды"""


class InvalidQueryException(InvalidDataException):
    """Ошибка не правильного query"""


class UnauthorizedException(DomainException):
    """Ошибка, что запрос не авторизован"""


class PermissionDeniedException(DomainException):
    """Ошибка, что не хватает доступов для выполнения запроса"""
