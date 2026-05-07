from typing import Any


class BaseApplicationException(Exception):
    def __init__(self, message: str, code: str | None = None, details: dict[str, Any] | None = None):
        self.code = code
        self.details = details
        super().__init__(message)
