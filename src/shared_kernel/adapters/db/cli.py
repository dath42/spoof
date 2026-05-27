from __future__ import annotations

import os
from pathlib import Path

import click
from alembic.config import CommandLine, Config

from src.shared_kernel.adapters.db.regex import DOMAIN_RE


# src/shared_kernel/adapters/db/cli.py -> parents[4] = корень репозитория
_PROJECT_ROOT = Path(__file__).resolve().parents[4]


def discover_migration_domains(project_root: Path | None = None) -> list[str]:
    """Домены с ``src/<домен>/adapters/db/orm_metadata.py`` (кроме shared_kernel)."""
    root = project_root or _PROJECT_ROOT
    domains: set[str] = set()
    for path in root.glob('src/*/adapters/db/orm_metadata.py'):
        domain = path.relative_to(root / 'src').parts[0]
        if DOMAIN_RE.match(domain):
            domains.add(domain)
    return sorted(domains)


def _run_alembic_for_domain(domain: str, alembic_argv: tuple[str, ...]) -> None:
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


@click.command(
    'migration-tool',
    context_settings={
        'ignore_unknown_options': True,
    },
    help=(
        'Alembic по домену: migration-tool <домен> <команда alembic> [аргументы…]\n'
        'Или для всех доменов: migration-tool --migrate-all [команда alembic …] (по умолчанию upgrade head).'
    ),
)
@click.option(
    '--migrate-all',
    is_flag=True,
    help='Выполнить команду alembic для каждого домена с orm_metadata (по умолчанию: upgrade head).',
)
@click.argument(
    'domain',
    type=str,
    required=False,
)
@click.argument(
    'alembic_argv',
    nargs=-1,
    type=click.UNPROCESSED,
)
def main(migrate_all: bool, domain: str | None, alembic_argv: tuple[str, ...]) -> None:
    if migrate_all:
        if domain is not None:
            raise click.ClickException('С --migrate-all не указывайте домен.')
        argv = alembic_argv or ('upgrade', 'head')
        domains = discover_migration_domains()
        if not domains:
            raise click.ClickException(
                'Не найдено доменов с src/<домен>/adapters/db/orm_metadata.py.',
            )
        for name in domains:
            click.echo(f'Домен {name}: {" ".join(argv)}', err=True)
            _run_alembic_for_domain(name, argv)
        return

    if not domain:
        raise click.ClickException(
            'Укажите домен (migration-tool <домен> <команда> …) или --migrate-all.',
        )
    if not DOMAIN_RE.match(domain):
        raise click.ClickException(
            'Имя домена: только латиница в нижнем регистре, цифры и подчёркивание, начало с буквы.',
        )
    if not alembic_argv:
        raise click.ClickException('После домена укажите команду alembic (например upgrade head).')

    _run_alembic_for_domain(domain, alembic_argv)
