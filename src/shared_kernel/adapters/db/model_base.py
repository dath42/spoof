from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Единый базовый класс ORM-моделей для всех доменов."""
