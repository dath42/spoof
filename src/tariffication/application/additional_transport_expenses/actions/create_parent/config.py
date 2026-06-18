from dataclasses import dataclass

from src.shared_kernel.application.config import Config


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseParentConfig(Config):
    max_nesting_depth: int
