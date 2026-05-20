from abc import ABC, abstractmethod

from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.abstract_rules import AbstractDomainServiceRule
from src.shared_kernel.domain.argument import Argument
from src.shared_kernel.domain.mixins import AsyncCheckRulesMixin
from src.shared_kernel.domain.result import DomainResult


class AbstractDomainService[RepoType: AbstractRepo](AsyncCheckRulesMixin[AbstractDomainServiceRule], ABC):
    """Базовый абстрактный класс для всех доменных сервисов"""

    def __init__(
        self,
        repo: RepoType,
    ):
        self.repo = repo

    @abstractmethod
    async def execute(self, argument: Argument) -> DomainResult: ...
