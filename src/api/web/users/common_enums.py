from src.shared_kernel.adapters.enums import LabeledStrEnum


class UserRoleEnum(LabeledStrEnum):
    LOGIST_OKS = 'LOGIST_OKS', 'Логист ОКС'
    LOGIST_KC = 'LOGIST_KC', 'Логист КЦ'
    MANAGER_OKS = 'MANAGER_OKS', 'Менеджер ОКС'
    ADMIN = 'ADMIN', 'Администратор'
    DOC_SPECIALIST = 'DOC_SPECIALIST', 'Документалист'
