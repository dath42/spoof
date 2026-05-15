from src.shared_kernel.adapters.enums import LabeledStrEnum


class VATEnum(LabeledStrEnum):
    WITHOUT_VAT = 'WITHOUT_VAT', 'Без НДС'
    VAT_22_PERCENT = 'VAT_22_PERCENT', 'НДС 22%'
