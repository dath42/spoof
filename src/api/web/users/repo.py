from abc import ABC

from src.api.web.users.application.repositories.user_profile import UserProfileForReadAbstractRepo


class UsersForReadAbstractRepo(
    UserProfileForReadAbstractRepo,
    ABC,
):
    """Композиция абстрактных репозиториев конкретных модулей"""
