class InvalidInboxEventPayload(Exception):
    """Ошибка, что полезная нагрузка InboxEvent не валидна"""


class InboxEventAlreadyExistsException(Exception):
    """Ошибка, что сообщение уже существует"""
