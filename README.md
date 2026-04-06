# Начало работы
## Локальная разработка
1. Инициализируйте виртуальное окружение `python -m venv .venv`
2. Активируйте виртуальное окружение в зависимости от вашей ОС
3. Установите менеджер пакетов uv `pip install uv`
4. Установите зависимости проекта `uv install`
5. Установите pre-commint хуки `pre-commit install`

## Миграции БД (Alembic)

Команда **`migration-tool`** появляется в PATH после установки проекта в окружение (`uv sync` или `pip install -e .`). Первый аргумент — **имя домена** (каталог `src/<домен>/`, например `calculation`); дальше идут те же подкоманды, что у `alembic`.

Перед запуском задайте **`DATABASE_DSN`** (см. `.env.example`). Для миграций URL с `postgresql+asyncpg` внутри инструмента заменяется на синхронный драйвер `postgresql+psycopg`.

### Сгенерировать ревизию

Пустая миграция:

```bash
migration-tool calculation revision -m "краткое описание"
```

Автогенерация по разнице моделей и схемы в БД:

```bash
migration-tool calculation revision --autogenerate -m "краткое описание"
```

Файлы ревизий создаются в `src/calculation/adapters/db/alembic/versions/` (для другого домена — в его `adapters/db/alembic/versions/`).

### Применить миграции

До последней ревизии:

```bash
migration-tool calculation upgrade head
```

Проверить текущую ревизию:

```bash
migration-tool calculation current
```

Альтернатива без установки скрипта: `python -m src.shared_kernel.adapters.db.cli <домен> …` из корня репозитория.