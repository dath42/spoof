from src.api.web.users.adapters.repositories.user_profile import (
    UserProfileForReadAlchemyRepo,
    UserProfileForReadInMemoryRepo,
)
from src.shared_kernel.adapters.repo import AlchemyBaseRepo


class UsersForReadAlchemyRepo(
    UserProfileForReadAlchemyRepo,
    AlchemyBaseRepo,
):
    """Композиция реализаций репозиториев конкретных модулей"""


class UsersForReadInMemoryRepo(
    UserProfileForReadInMemoryRepo,
):
    """Композиция реализаций in-memory репозиториев конкретных модулей для тестов"""

    def __init__(self):
        super().__init__()
