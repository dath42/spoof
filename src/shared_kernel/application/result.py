from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult


@dataclass(frozen=True)
class Result:
    @classmethod
    def from_domain_result(cls, result: DomainResult) -> Result:
        pass
