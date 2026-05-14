from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.abstract_rules import AbstractDomainServiceRule
from src.shared_kernel.domain.mixins import AsyncCheckRulesMixin


class DomainService[RepoType: AbstractRepo](AsyncCheckRulesMixin[AbstractDomainServiceRule]):
    """Базовый класс для всех доменных сервисов"""

    def __init__(
        self,
        repo: RepoType,
    ):
        self.repo = repo
