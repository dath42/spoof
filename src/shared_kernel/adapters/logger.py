from __future__ import annotations

import logging
import sys
from typing import Any

import loguru
import orjson

from src.config import settings
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.log_context import get_or_create_log_context


def format_message(msg: Any, *args) -> str:
    """
    Поддержка обоих форматов в одном логгере:
    - Стиль logging: msg % args → возвращает готовую строку.
    - Стиль loguru: в msg — плейсхолдеры `{}`, плюс args; иначе msg без изменений.
    """
    if not args:
        return str(msg)
    try:
        return str(msg) % args
    except (TypeError, ValueError):
        return str(msg)


class ConsoleJsonLogger(AbstractLogger):
    FILTER_KEYWORD: str = 'json_format'

    def __init__(self, *, level: int | None = None):
        if not level:
            level = logging.INFO

        loguru.logger.add(
            sys.stdout,
            level=level,
            format='{extra[json]}',
            filter=lambda record: self.FILTER_KEYWORD in record['extra'],
        )
        self._logger = loguru.logger.bind(**{self.FILTER_KEYWORD: True})

    def debug(self, msg, *args, **kwargs):
        formatted_msg = format_message(msg, *args)
        self._logger.patch(
            self._patch_extra_dict_with_logging_dict,
        ).debug(
            formatted_msg,
            *args,
            **kwargs,
        )

    def info(self, msg, *args, **kwargs):
        formatted_msg = format_message(msg, *args)
        self._logger.patch(
            self._patch_extra_dict_with_logging_dict,
        ).info(
            formatted_msg,
            *args,
            **kwargs,
        )

    def error(self, msg, *args, **kwargs):
        formatted_msg = format_message(msg, *args)
        self._logger.patch(
            self._patch_extra_dict_with_logging_dict,
        ).error(
            formatted_msg,
            *args,
            **kwargs,
        )

    def exception(self, msg, *args, exc_info=True, **kwargs):
        formatted_msg = format_message(msg, *args)
        self._logger.patch(
            self._patch_extra_dict_with_logging_dict,
        ).exception(
            formatted_msg,
            *args,
            exc_info=exc_info,
            **kwargs,
        )

    def warning(self, msg, *args, **kwargs):
        formatted_msg = format_message(msg, *args)
        self._logger.patch(
            self._patch_extra_dict_with_logging_dict,
        ).warning(
            formatted_msg,
            *args,
            **kwargs,
        )

    @staticmethod
    def _patch_extra_dict_with_logging_dict(record: loguru.Record) -> None:
        log_context = get_or_create_log_context()
        log_context_dict = log_context.as_dict_v1(record=record)

        record['extra'].update(json=orjson.dumps(log_context_dict, default=str).decode('utf-8'))


class ConsolePlainLogger(AbstractLogger):
    """Плоский текст в stdout; длинные сообщения режутся на части по лимиту."""

    FILTER_KEYWORD: str = 'console_plain'
    _FORMAT = '[{time:YYYY-MM-DD HH:mm:ss.SSS}] [{file.path}] [{level}] line {line}: {message}'

    def __init__(self, *, level: int | None = None, limit: int | None = None) -> None:
        if not level:
            level = logging.INFO

        self._limit = limit if limit is not None else settings.logging.max_log_part_length
        loguru.logger.add(
            sys.stdout,
            level=level,
            format=self._FORMAT,
            filter=lambda record: self.FILTER_KEYWORD in record['extra'],
            diagnose=False,
            colorize=True,
        )
        self._logger = loguru.logger.bind(**{self.FILTER_KEYWORD: True})

    def debug(self, msg, *args, **kwargs):
        formatted_msg: str = format_message(msg, *args)
        for part in self._split(formatted_msg):
            self._caller().debug(part, **kwargs)

    def info(self, msg, *args, **kwargs):
        formatted_msg: str = format_message(msg, *args)
        for part in self._split(formatted_msg):
            self._caller().info(part, **kwargs)

    def warning(self, msg, *args, **kwargs):
        formatted_msg: str = format_message(msg, *args)
        for part in self._split(formatted_msg):
            self._caller().warning(part, **kwargs)

    def error(self, msg, *args, **kwargs):
        formatted_msg: str = format_message(msg, *args)
        for part in self._split(formatted_msg):
            self._caller().error(part, **kwargs)

    def exception(self, msg, *args, exc_info=True, **kwargs):
        formatted_msg: str = format_message(msg, *args)
        for part in self._split(formatted_msg):
            if exc_info:
                self._caller().exception(part, **kwargs)
            else:
                self._caller().error(part, **kwargs)

    def _split(self, text: str) -> list[str]:
        return [text[i : i + self._limit] for i in range(0, len(text), self._limit)]

    def _caller(self) -> loguru.Logger:
        return self._logger.opt(depth=1)


loguru.logger.remove()
console_json_logger = ConsoleJsonLogger(level=logging.INFO)
console_plain_logger = ConsolePlainLogger(level=logging.INFO)


def get_json_logger() -> AbstractLogger:
    return console_json_logger


def get_logger() -> AbstractLogger:
    return console_plain_logger
