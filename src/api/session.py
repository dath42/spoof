from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyHeader

from src.api.app_pool import AppPool, get_app_pool
from src.users.application.app import UsersApplication
from src.users.application.repo.dto import GetSessionRepoOutput
from src.users.domain.permissions import PermissionEnum
from src.users.domain.repo import UsersAbstractRepo


TOKEN_SCHEME = 'Token'
api_key_scheme = APIKeyHeader(name='Authorization')


async def get_users_repo(
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
) -> UsersAbstractRepo:
    return app_pool[UsersApplication].repo


async def get_user_session(
    request: Request,
    repo: Annotated[UsersAbstractRepo, Depends(get_users_repo)],
    token: Annotated[str, Depends(api_key_scheme)],
) -> GetSessionRepoOutput:
    scheme, _, param = token.partition(' ')
    if not (scheme and param) or scheme != TOKEN_SCHEME:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='API ключ передан неверно',
            headers={'WWW-Authenticate': 'Authorization'},
        )
    session_dto = await repo.get_session(session_token=UUID(param))
    if not session_dto:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Неверный API ключ',
            headers={'WWW-Authenticate': 'Authorization'},
        )
    return session_dto


def permission_covers(granted: PermissionEnum | str, required: PermissionEnum | str) -> bool:
    if granted == required:
        return True
    granted_base, granted_action = granted.rsplit('.', 1)
    required_base, required_action = required.rsplit('.', 1)
    if granted_base != required_base:
        return False
    return granted_action == 'rw' and required_action == 'ro'


def has_all_permissions(granted: set[PermissionEnum | str], required: set[PermissionEnum | str]) -> bool:
    return all(any(permission_covers(g, r) for g in granted) for r in required)


def required_permissions(permissions: set[PermissionEnum | str]):
    """Для доступа к ресурсу пользователь должен принадлежать к одному из указанных типов"""

    async def wrapper(session: Annotated[GetSessionRepoOutput, Depends(get_user_session)]):
        if not has_all_permissions(session.permissions, permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail='Недостаточно прав для выполнения операции',
            )

    return wrapper
