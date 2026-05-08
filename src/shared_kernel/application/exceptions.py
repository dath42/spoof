from src.shared_kernel.domain.exceptions import BaseDomainException, InvalidDataException


class ApplicationException(BaseDomainException):
    """Ошибка уровня application"""


class InvalidCommandException(InvalidDataException):
    """Ошибка не правильной команды"""


class InvalidQueryException(InvalidDataException):
    """Ошибка не правильного query"""


class UnauthorizedException(BaseDomainException):
    """Ошибка, что запрос не авторизован"""


class PermissionDeniedException(BaseDomainException):
    """Ошибка, что не хватает доступов для выполнения запроса"""


class EmptyOutboxException(BaseDomainException):
    """Ошибка, что отсутствует outbox"""
