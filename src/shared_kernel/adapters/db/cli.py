from __future__ import annotations

import os
from pathlib import Path

import click
from alembic.config import CommandLine, Config

from src.shared_kernel.adapters.db.alembic.env import DOMAIN_RE

# src/shared_kernel/adapters/db/cli.py -> parents[4] = корень репозитория
_PROJECT_ROOT = Path(__file__).resolve().parents[4]


@click.command(
    'migration-tool',
    context_settings={
        'ignore_unknown_options': True,
    },
    help='Alembic с обязательным доменом: migration-tool <домен> <команда alembic> [аргументы...]',
)
@click.argument(
    'domain',
    type=str,
    required=True,
)
@click.argument(
    'alembic_argv',
    nargs=-1,
    type=click.UNPROCESSED,
)
def main(domain: str, alembic_argv: tuple[str, ...]) -> None:
    """Первый аргумент — имя домена (каталог src/<домен>/), далее — аргументы alembic."""
    if not DOMAIN_RE.match(domain):
        raise click.ClickException(
            'Имя домена: только латиница в нижнем регистре, цифры и подчёркивание, начало с буквы.',
        )
    if not alembic_argv:
        raise click.ClickException('После домена укажите команду alembic (например upgrade head).')

    os.chdir(_PROJECT_ROOT)
    versions_dir = (_PROJECT_ROOT / 'src' / domain / 'adapters' / 'db' / 'alembic' / 'versions').resolve()
    versions_dir.mkdir(parents=True, exist_ok=True)

    argv = ['-x', f'domain={domain}', *alembic_argv]
    cmdline = CommandLine(prog='migration-tool')
    options = cmdline.parser.parse_args(argv)
    if not hasattr(options, 'cmd'):
        cmdline.parser.error('too few arguments')

    toml, ini = cmdline._inis_from_config(options)
    cfg = Config(
        file_=ini,
        toml_file=toml,
        ini_section=options.name,
        cmd_opts=options,
    )
    cfg.set_main_option('version_locations', str(versions_dir))
    cmdline.run_cmd(cfg, options)
