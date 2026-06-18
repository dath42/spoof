from dataclasses import dataclass

from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class CustomsCodesIntrastatResultDTO:
    id: int
    name: str
    is_raw_materials: bool
    description: str | None


@dataclass(frozen=True)
class GetCustomsCodesIntrastatResult(Result):
    customs_codes_intrastat: tuple[CustomsCodesIntrastatResultDTO, ...]
    total_count: int
