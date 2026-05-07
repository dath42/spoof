from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Command:
    """Базовая команда для inbox и application-слоя. Конкретные команды — только dataclass, наследующие этот тип."""
