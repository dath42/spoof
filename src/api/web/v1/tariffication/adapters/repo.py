from src.api.web.v1.tariffication.domain.repo import TarifficationForReadAbstractRepo
from src.shared_kernel.adapters.repo import AlchemyBaseRepo


class TarifficationForReadAlchemyRepo(TarifficationForReadAbstractRepo, AlchemyBaseRepo):
    pass
