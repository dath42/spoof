from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class Command:
    def to_argument(self) -> Argument:
        pass
