from src.api.web.tariffication.domain.repo import TarifficationForReadAbstractRepo
from src.shared_kernel.adapters.repo import AlchemyBaseRepo


class TarifficationForReadAlchemyRepo(TarifficationForReadAbstractRepo, AlchemyBaseRepo):
    pass
