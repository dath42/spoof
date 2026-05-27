from __future__ import annotations

from contextvars import ContextVar
from dataclasses import asdict, dataclass, field, is_dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Any

from src.config import settings
from src.shared_kernel.application.utils.string import truncate_values


if TYPE_CHECKING:
    from loguru import Record


class TriggerTypeEnum(StrEnum):
    REQUEST = 'request'
    TASK = 'task'
    EVENT = 'event'


@dataclass(frozen=True)
class TriggerData:
    type: TriggerTypeEnum
    endpoint: str | None = None
    http_method: str | None = None
    task: str | None = None
    routing_key: str | None = None
    user_id: str | None = None


def _serialize_io(obj: Any) -> dict[str, Any]:
    name = type(obj).__name__
    if is_dataclass(obj) and not isinstance(obj, type):
        data = truncate_values(
            data=asdict(obj),
            max_value_len=settings.logging.max_rest_logging_value_length,
        )
    else:
        data = truncate_values(
            data=str(obj),
            max_value_len=settings.logging.max_rest_logging_value_length,
        )
    return {'name': name, 'data': data}


@dataclass
class LogContext:
    """Контекст для структурированных JSON-логов (скелет по образцу t12, без доменных типов)."""

    bounded_context: str | None = None
    action: Any | None = None
    trigger: TriggerData | None = None
    input: Any | None = None
    output: Any | None = None
    aggregate: Any | None = None
    events: list[Any] = field(default_factory=list)
    error: Any | None = None

    def as_dict_v1(self, record: Record) -> dict[str, Any]:
        return {
            'log_format_ver': '1.0',
            'message': record['message'],
            'level': record['level'].name,
            'timestamp': record['time'],
            'bounded_context': self.bounded_context,
            'action': type(self.action).__name__ if self.action else None,
            'trigger': {
                'type': self.trigger.type.value,
                'endpoint': self.trigger.endpoint,
                'http_method': self.trigger.http_method,
                'task': self.trigger.task,
                'routing_key': self.trigger.routing_key,
                'user_id': self.trigger.user_id,
            }
            if self.trigger
            else None,
            'input_data': _serialize_io(self.input) if self.input is not None else None,
            'output_data': _serialize_io(self.output) if self.output is not None else None,
            'domain_context': {
                'aggregate': {
                    'id': getattr(self.aggregate, 'id', None),
                    'name': type(self.aggregate).__name__,
                    'guid': None,
                }
                if self.aggregate is not None
                else None,
                'events_produced': [
                    {
                        'name': type(event).__name__,
                        'data': truncate_values(
                            data=asdict(event) if is_dataclass(event) else {'repr': str(event)},
                            max_value_len=settings.logging.max_rest_logging_value_length,
                        ),
                    }
                    for event in self.events
                ],
            },
            'error': {
                'message': str(self.error),
                'code': getattr(self.error, 'code', None),
            }
            if self.error is not None
            else None,
        }


log_context_var: ContextVar[LogContext] = ContextVar('log_context')


def get_or_create_log_context() -> LogContext:
    try:
        return log_context_var.get()
    except LookupError:
        ctx = LogContext()
        log_context_var.set(ctx)
        return ctx
