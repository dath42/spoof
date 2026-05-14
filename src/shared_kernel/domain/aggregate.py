from dataclasses import dataclass

from src.shared_kernel.domain.abstract_rules import AbstractDomainRule
from src.shared_kernel.domain.mixins import CheckRulesMixin, IdEqMixin, IdHashMixin


@dataclass
class AggregateRoot(IdHashMixin, IdEqMixin, CheckRulesMixin):
    """Базовый класс агрегата"""

    id: int | None
    init_rules: list[type[AbstractDomainRule]] | None = None

    def __post_init__(self):
        if self.init_rules:
            self.check_init_rules(obj=self, rules=self.init_rules)
