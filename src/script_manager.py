import asyncio
from uuid import uuid4

import click

from src.app_pool import AppPool
from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.adapters.logger import get_json_logger
from src.shared_kernel.application.app import AbstractApplication
from src.shared_kernel.application.command import Command
from src.users.application.actions.actualize_permissions.command import ActualizePermissionsCommand
from src.users.application.actions.create_superuser.command import CreateSuperuserCommand
from src.users.application.app import UsersApplication


class ScriptManager:
    DOMAIN_APPLICATION_MAP: dict[str, AbstractApplication] = {  # noqa: RUF012
        'users': UsersApplication,
    }
    SCRIPT_COMMAND_MAP: dict[str, Command] = {  # noqa: RUF012
        'actualize_permissions': ActualizePermissionsCommand,
        'create_superuser': CreateSuperuserCommand,
    }

    def __init__(self):
        self.logger = get_json_logger()
        self.app_pool = AppPool(logger=self.logger)

    def run_script(self, domain: str, script: str, cli_params: tuple[str]):
        app_cls = self.DOMAIN_APPLICATION_MAP.get(domain)
        if app_cls is None:
            raise KeyError(f'Неизвестный домен: {domain!r}')
        cmd_type = self.SCRIPT_COMMAND_MAP.get(script)
        kwargs = self._parse_cli_params(cli_params)

        if cmd_type is None:
            raise KeyError(f'Неизвестный скрипт: {script!r}')
        asyncio.run(self._run_script(app_cls, cmd_type(**kwargs)))

    @staticmethod
    def _parse_cli_params(params: tuple[str, ...]) -> dict[str, str]:
        kwargs: dict[str, str] = {}
        for raw in params:
            if '=' not in raw:
                raise click.ClickException(
                    f'Параметр должен быть в формате key=value, получено: {raw!r}',
                )
            key, value = raw.split('=', 1)
            key = key.strip()
            if not key:
                raise click.ClickException(f'Пустой ключ в параметре: {raw!r}')
            if key in kwargs:
                raise click.ClickException(f'Параметр {key!r} указан более одного раза')
            kwargs[key] = value.strip()
        return kwargs

    async def _run_script(self, app_cls: type[AbstractApplication], cmd: Command):
        await self.app_pool.startup()
        try:
            app = self.app_pool.applications[app_cls]
            with correlation_id_scope(uuid4()):
                await app.call_command_action(cmd=cmd)
        finally:
            await self.app_pool.shutdown()


@click.group(invoke_without_command=True)
@click.option(
    '--domain',
    '-d',
    required=True,
    help=f'Домен, из которого будет запускаться скрипт. Например, {ScriptManager.DOMAIN_APPLICATION_MAP.keys()}',
)
@click.option(
    '--script',
    '-s',
    required=True,
    help=f'Название скрипта. Например, {ScriptManager.SCRIPT_COMMAND_MAP.keys()}',
)
@click.option(
    '--param',
    '-p',
    'cli_params',
    required=False,
    multiple=True,
    metavar='KEY=VALUE',
    help='Параметры команды. Пример: -p email=admin@example.com',
)
def run_script(domain: str, script: str, cli_params: tuple[str]):
    """CLI приложения."""
    try:
        ScriptManager().run_script(domain=domain, script=script, cli_params=cli_params)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


if __name__ == '__main__':
    run_script()
