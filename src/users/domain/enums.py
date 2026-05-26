from enum import StrEnum


class SessionStatusEnum(StrEnum):
    ACTIVE = 'ACTIVE'
    EXPIRED = 'EXPIRED'
    REVOKED = 'REVOKED'
    REPLACED = 'REPLACED'
