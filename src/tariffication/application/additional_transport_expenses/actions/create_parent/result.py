from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseParentResult(Result):
    id: int
