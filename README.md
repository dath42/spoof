# Начало работы

## Локальная разработка

1. Инициализируйте виртуальное окружение `python -m venv .venv`
2. Активируйте виртуальное окружение в зависимости от вашей ОС
3. Установите менеджер пакетов uv `pip install uv`
4. Установите зависимости проекта `uv sync`
5. Установите pre-commit хуки `pre-commit install`
6. Скопируйте `.env.example` в `.env` и при необходимости измените значения

## Docker Compose

Для локального стека используйте файл под вашу ОС (отличается только монтирование `./src` — на macOS добавлен флаг `:cached` для Docker Desktop):

| ОС | Файл | Запуск |
|----|------|--------|
| Linux | `docker-compose.linux.yml` | `docker compose -f docker-compose.linux.yml up --build` |
| macOS | `docker-compose.macos.yml` | `docker compose -f docker-compose.macos.yml up --build` |
| Windows | `docker-compose.win.yml` | `docker compose -f docker-compose.win.yml up --build` |

Эталонная структура (без привязки к ОС): `docker-compose.yml`.

Переменные портов и имени проекта — в `.env` (секция «Docker Compose» в `.env.example`). В контейнерах приложения `POSTGRES_HOST=db` и `RABBITMQ_HOST=mq`; при запуске воркеров на хосте укажите `localhost` и порты из `COMPOSE_*`.

### Сервисы

- **db**, **mq** — PostgreSQL и RabbitMQ с healthcheck.
- **migrate** — однократный прогон миграций (`migration-tool --migrate-all`); от него зависят остальные сервисы приложения.
- **app**, **admin** — HTTP API и админка (Uvicorn).
- **tariffication-*** — фоновые воркеры домена `tariffication` (outbox, inbox, планировщик); см. раздел ниже.

Только инфраструктура и миграции:

```bash
docker compose -f docker-compose.linux.yml up db mq migrate
```

Отдельный воркер (пример):

```bash
docker compose -f docker-compose.linux.yml up tariffication-publisher
```

## Фоновые воркеры (outbox / inbox / scheduler)

Скрипты объявлены в `[project.scripts]` (`pyproject.toml`) и доступны после `uv sync` как `uv run <команда> …`. Первый аргумент — **имя домена** (каталог `src/<домен>/`, например `tariffication`). Для домена в коде должны быть зарегистрированы соответствующие методы `_register_<домен>_…` в менеджере.

Перед запуском задайте переменные из `.env` (`POSTGRES_*`, `RABBITMQ_*` и настройки домена). БД и RabbitMQ должны быть доступны.

| Команда | Назначение |
|---------|------------|
| `publisher <домен>` | Читает outbox в БД и публикует события в RabbitMQ |
| `failed-publisher <домен>` | То же для записей outbox в статусе failed |
| `inbox <домен>` | Подписчик RabbitMQ: принимает сообщения и пишет в inbox |
| `subscriber <домен>` | Обрабатывает записи inbox из БД (команды приложения) |
| `failed-subscriber <домен>` | Обработка failed-записей inbox |
| `scheduler <домен>` | APScheduler: cron/date-задачи домена, синхронизация с `scheduler_jobs` в БД |

Примеры для домена `tariffication`:

```bash
uv run publisher tariffication
uv run failed-publisher tariffication
uv run inbox tariffication
uv run subscriber tariffication
uv run failed-subscriber tariffication
uv run scheduler tariffication
```

Остановка — `Ctrl+C` (менеджеры перехватывают `KeyboardInterrupt` и корректно закрывают соединения).

### Inbox: фильтр по action

Команды `inbox`, `subscriber`, `failed-subscriber` поддерживают повторяемую опцию `--action-name` — обрабатываются только указанные action; без опций передаётся пустой список (поведение по умолчанию в коде домена):

```bash
uv run subscriber tariffication --action-name some_action --action-name other_action
```

### Scheduler: несколько доменов

```bash
uv run scheduler tariffication other_domain
uv run scheduler all
```

`all` запускает планировщики для всех доменов из `SchedulerManager.ALL_DOMAINS`. Добавление нового домена описано в docstring `src/scheduler_manager.py`.

## Ruff в PyCharm

Подсветка замечаний Ruff прямо в редакторе поддерживается **встроенным Ruff** в PyCharm начиная с **версии 2025.3**. Обновите IDE до актуальной 2025.3+ (или новее), иначе интерактивная диагностика из коробки может быть недоступна.

**Как включить**

1. Откройте **Settings / Preferences** (Ctrl+Alt+S).
2. Перейдите в **Languages & Frameworks** → **Python** → **Ruff** (в некоторых сборках путь: **Python** → **Tools** → **Ruff**).
3. Включите **Enable**.
4. Укажите способ запуска: интерпретатор проекта (рекомендуется тот же venv, куда вы ставили зависимости через `uv sync` — в проекте уже есть `ruff` в dev-зависимостях) или явный путь к бинарнику `ruff`.

Правила линтера и форматтера задаются в `pyproject.toml` (`[tool.ruff]`). Если подсветки нет, проверьте, что для модуля выбран нужный интерпретатор и что в **Editor** → **Inspections** для Python не отключены проверки Ruff.

## Миграции БД (Alembic)

CLI: **`migration-tool`** (`src/shared_kernel/adapters/db/cli.py`), после `uv sync` — `uv run migration-tool …`.

Домен — каталог `src/<домен>/` с файлом `adapters/db/orm_metadata.py`. Инструмент подставляет `-x domain=<домен>`, каталог ревизий — `src/<домен>/adapters/db/alembic/versions/` (создаётся при необходимости). URL БД берётся из настроек приложения (`POSTGRES_*` в `.env` → `settings.db.sync_dsn`, драйвер `postgresql+psycopg`).

### Один домен

Синтаксис: `migration-tool <домен> <команда alembic> [аргументы…]` — те же подкоманды, что у `alembic` (`upgrade`, `revision`, `current`, `history`, …).

Проверить текущую ревизию:

```bash
uv run migration-tool tariffication current
```

Применить до `head`:

```bash
uv run migration-tool tariffication upgrade head
```

### Все домены сразу

Флаг **`--migrate-all`** находит домены через `discover_migration_domains()` (все `src/*/adapters/db/orm_metadata.py` с валидным именем домена) и выполняет одну и ту же alembic-команду для каждого. Без дополнительных аргументов — **`upgrade head`**:

```bash
uv run migration-tool --migrate-all
```

Другая команда для всех доменов:

```bash
uv run migration-tool --migrate-all current
```

В Docker Compose сервис **migrate** вызывает `uv run migration-tool --migrate-all` после готовности `db` и `mq`.

С `--migrate-all` имя домена указывать нельзя.

### Сгенерировать ревизию

Пустая миграция:

```bash
uv run migration-tool tariffication revision -m "краткое описание"
```

Автогенерация по разнице моделей и схемы в БД:

```bash
uv run migration-tool tariffication revision --autogenerate -m "краткое описание"
```

Файлы ревизий: `src/tariffication/adapters/db/alembic/versions/` (для другого домена — в его `adapters/db/alembic/versions/`).
