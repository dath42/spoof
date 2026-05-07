from src.shared_kernel.adapters.db.session_manager import AbstractSessionManager
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class AlchemyBaseRepo(AbstractRepo):
    def __init__(self, session_manager: AbstractSessionManager):
        self.session_manager = session_manager
