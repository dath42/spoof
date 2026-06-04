from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import jwt
from aiohttp import ClientSession, ClientTimeout

from src.users.application.repo.dto import DigitalProfileRepoOutput
from src.users.domain.exceptions import DigitalProfileBadRequestError
from src.users.domain.repo import DigitalProfileAbstractRepo


if TYPE_CHECKING:
    from src.shared_kernel.application.abstract_logger import AbstractLogger

from src.users.adapters.schemas import DigitalProfileSchema


class DigitalProfileRepo(DigitalProfileAbstractRepo):
    def __init__(
        self,
        logger: AbstractLogger,
        is_digital_profile_mock_enabled: bool,
        base_site_url: str,
        digital_profile_mock_response: str,
        digital_profile_session_timeout: int,
        digital_profile_client_id: str,
        digital_profile_secret: str,
        digital_profile_result_url: str,
    ):
        self._headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        self.digital_profile_session_timeout = ClientTimeout(total=digital_profile_session_timeout)
        self.logger = logger
        self.is_digital_profile_mock_enabled = is_digital_profile_mock_enabled
        self.digital_profile_mock_response = digital_profile_mock_response
        self.digital_profile_client_id = digital_profile_client_id
        self.digital_profile_secret = digital_profile_secret
        self.digital_profile_result_url = digital_profile_result_url
        self.base_site_url = base_site_url

    async def login(self, code: str, redirect_uri: str) -> DigitalProfileRepoOutput:
        request_data = {
            'client_id': self.digital_profile_client_id,
            'client_secret': self.digital_profile_secret,
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': redirect_uri,
        }
        token_auth_url = self.digital_profile_result_url

        response_dict = await self._make_request(url=token_auth_url, payload=request_data)
        self.logger.info(f'DigitalProfileRepo: Успешный запрос логина в ЦП: {response_dict}')
        access_token_str = response_dict['access_token']
        refresh_token_str = response_dict['refresh_token']
        try:
            digital_profile_dict = jwt.decode(access_token_str, options={'verify_signature': False})
        except Exception as exc:
            self.logger.exception(f'DigitalProfileRepo: ошибка при декодировании токена: {exc}')
            raise DigitalProfileBadRequestError(
                message=f'DigitalProfileRepo: Произошла ошибка при обработке ответа ЦП: {response_dict}',
            ) from exc
        schema = DigitalProfileSchema(**digital_profile_dict, refresh_token=refresh_token_str)
        return DigitalProfileRepoOutput(**schema.model_dump())

    async def refresh(self, refresh_token: str, redirect_uri: str | None = None) -> DigitalProfileRepoOutput:
        request_data = {
            'client_id': self.digital_profile_client_id,
            'client_secret': self.digital_profile_secret,
            'grant_type': 'refresh_token',
            'refresh_token': refresh_token,
            'redirect_url': redirect_uri or self.base_site_url,
        }
        token_auth_url = self.digital_profile_result_url

        response_dict = await self._make_request(url=token_auth_url, payload=request_data)
        self.logger.info(f'DigitalProfileRepo: Успешный запрос рефреша в ЦП: {response_dict}')
        access_token_str = response_dict['access_token']
        refresh_token_str = response_dict['refresh_token']
        try:
            digital_profile_dict = jwt.decode(access_token_str, options={'verify_signature': False})
        except Exception as exc:
            self.logger.exception(f'DigitalProfileRepo: ошибка при декодировании токена: {exc}')
            raise DigitalProfileBadRequestError(
                message=f'DigitalProfileRepo: Произошла ошибка при обработке ответа ЦП: {response_dict}',
            ) from exc
        schema = DigitalProfileSchema(**digital_profile_dict, refresh_token=refresh_token_str)
        return DigitalProfileRepoOutput(**schema.model_dump())

    async def _make_request(self, url: str, payload: dict[str, str]) -> dict[str, Any]:
        if self.is_digital_profile_mock_enabled:
            return json.loads(self.digital_profile_mock_response)
        async with ClientSession(timeout=self.digital_profile_session_timeout, headers=self._headers) as session:
            request_coro = session.post(url=url, data=payload)
            try:
                response = await request_coro
            except Exception as exc:
                raise DigitalProfileBadRequestError(
                    message='При запросе к цифровому профилю возникла ошибка',
                ) from exc
            response_dict = await response.json()
            if response.status != 200:
                self.logger.error(
                    f'DigitalProfileRepo: Произошла ошибка при запросе: {response_dict}',
                )
                raise DigitalProfileBadRequestError(
                    message=f'DigitalProfileRepo: Произошла ошибка при запросе: {response_dict}',
                )
            return response_dict


class DigitalProfileInMemoryRepo(DigitalProfileAbstractRepo):
    def __init__(self):
        super().__init__()
        self.objects: dict[str, DigitalProfileRepoOutput] = {}

    async def login(self, code: str, redirect_uri: str) -> DigitalProfileRepoOutput:
        digital_profile = self.objects.get(code)
        if digital_profile is None:
            raise DigitalProfileBadRequestError(
                message=f'DigitalProfileRepo: Произошла ошибка при запросе: {code}',
            )
        return digital_profile

    async def refresh(self, refresh_token: str, redirect_uri: str | None = None) -> DigitalProfileRepoOutput:
        code = next(
            (code for code in self.objects if self.objects[code].refresh_token == refresh_token),
            None,
        )
        if code is None:
            raise DigitalProfileBadRequestError(
                message=f'DigitalProfileRepo: Произошла ошибка при запросе: {refresh_token}',
            )
        return self.objects[code]
