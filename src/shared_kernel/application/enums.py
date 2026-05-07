from enum import Enum


class OutboxEventStatusesEnum(Enum):
    NEW = 'NEW'
    PUBLISHING = 'PUBLISHING'
    PUBLISHED = 'PUBLISHED'
    FAILED = 'FAILED'
    DEAD = 'DEAD'


class InboxEventStatusesEnum(Enum):
    RECEIVED = 'RECEIVED'
    PROCESSING = 'PROCESSING'
    PROCESSED = 'PROCESSED'
    FAILED = 'FAILED'
    DEAD = 'DEAD'


class InboxOutboxEventTypesEnum(Enum):
    DOMAIN = 'DOMAIN'
    INTEGRATION = 'INTEGRATION'
