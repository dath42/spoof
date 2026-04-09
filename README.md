# Начало работы
## Локальная разработка
1. Инициализируйте виртуальное окружение `python -m venv .venv`
2. Активируйте виртуальное окружение в зависимости от вашей ОС
3. Установите менеджер пакетов uv `pip install uv`
4. Установите зависимости проекта `uv sync`
5. Установите pre-commit хуки `pre-commit install`

## Ruff в PyCharm

Подсветка замечаний Ruff прямо в редакторе поддерживается **встроенным Ruff** в PyCharm начиная с **версии 2025.3**. Обновите IDE до актуальной 2025.3+ (или новее), иначе интерактивная диагностика из коробки может быть недоступна.

**Как включить**

1. Откройте **Settings / Preferences** (Ctrl+Alt+S).
2. Перейдите в **Languages & Frameworks** → **Python** → **Ruff** (в некоторых сборках путь: **Python** → **Tools** → **Ruff**).
3. Включите **Enable**.
4. Укажите способ запуска: интерпретатор проекта (рекомендуется тот же venv, куда вы ставили зависимости через `uv sync` — в проекте уже есть `ruff` в dev-зависимостях) или явный путь к бинарнику `ruff`.

Правила линтера и форматтера задаются в `pyproject.toml` (`[tool.ruff]`). Если подсветки нет, проверьте, что для модуля выбран нужный интерпретатор и что в **Editor** → **Inspections** для Python не отключены проверки Ruff.

## Миграции БД (Alembic)

Команда **`migration-tool`** появляется в PATH после установки проекта в окружение (`uv sync` или `pip install -e .`). Первый аргумент — **имя домена** (каталог `src/<домен>/`, например `tariffication`); дальше идут те же подкоманды, что у `alembic`.

Перед запуском задайте **`DATABASE_DSN`** (см. `.env.example`). Для миграций URL с `postgresql+asyncpg` внутри инструмента заменяется на синхронный драйвер `postgresql+psycopg`.

### Сгенерировать ревизию

Пустая миграция:

```bash
migration-tool tariffication revision -m "краткое описание"
```

Автогенерация по разнице моделей и схемы в БД:

```bash
migration-tool tariffication revision --autogenerate -m "краткое описание"
```

Файлы ревизий создаются в `src/tariffication/adapters/db/alembic/versions/` (для другого домена — в его `adapters/db/alembic/versions/`).

### Применить миграции

До последней ревизии:

```bash
migration-tool tariffication upgrade head
```

Проверить текущую ревизию:

```bash
migration-tool tariffication current
```

Альтернатива без установки скрипта: `python -m src.shared_kernel.adapters.db.cli <домен> …` из корня репозитория.