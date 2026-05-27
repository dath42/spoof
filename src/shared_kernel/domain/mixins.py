from __future__ import annotations

import asyncio
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from src.shared_kernel.domain.abstract_rules import AbstractAsyncRule, AbstractDomainRule


if TYPE_CHECKING:
    from src.shared_kernel.domain.aggregate import AggregateRoot
    from src.shared_kernel.domain.entity import Entity
    from src.shared_kernel.domain.value import Value


class IdHashMixin:
    """Миксин добавляет метод __hash__, считающий хэш для объекта от его id."""

    def __hash__(self) -> int:
        return hash(getattr(self, 'id', None))


class IdEqMixin:
    """Миксин добавляет метод __eq__, сравнивающий объекты по их id."""

    def __eq__(self, __o: Any) -> bool:
        if isinstance(__o, type(self)):
            return getattr(self, 'id', None) == getattr(__o, 'id', None)
        return False


class CheckRulesMixin:
    """Миксин, проверяет бизнес-правила (Rules)."""

    @staticmethod
    def check_rules(
        rules: Sequence[AbstractDomainRule],
        raise_exc: bool = True,
    ) -> bool:
        if raise_exc:
            for rule in rules:
                CheckRulesMixin.check_rule(rule, raise_exc=True)
            return True

        return all([CheckRulesMixin.check_rule(rule, raise_exc=False) for rule in rules])

    @staticmethod
    def check_rule(
        rule: AbstractDomainRule,
        raise_exc: bool = True,
    ) -> bool:
        if rule.is_broken():
            if raise_exc:
                raise rule.exception_class(message=rule.message, code=rule.exception_code)
            return False
        return True

    @staticmethod
    def check_init_rules(
        obj: AggregateRoot | Entity | Value,
        rules: Sequence[type[AbstractDomainRule]],
    ):
        for rule in rules:
            rule_obj = rule(obj=obj)
            CheckRulesMixin.check_rule(rule=rule_obj, raise_exc=True)


class AsyncCheckRulesMixin[RuleType: AbstractAsyncRule]:
    """Миксин, проверяет асинхронные бизнес-правила (Rules)."""

    @staticmethod
    async def check_rules(rules: list[RuleType], raise_exc: bool = True) -> bool:
        if raise_exc:
            for rule in rules:
                await AsyncCheckRulesMixin.check_rule(rule, raise_exc=True)
            return True

        return all(
            await asyncio.gather(*[AsyncCheckRulesMixin.check_rule(rule, raise_exc=False) for rule in rules]),
        )

    @staticmethod
    async def check_rule(rule: RuleType, raise_exc: bool = True) -> bool:
        if await rule.is_broken():
            if raise_exc:
                raise rule.exception_class(
                    message=rule.message,
                    code=rule.exception_code,
                    details=rule.details,
                )
            return False
        return True
