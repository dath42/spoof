"""lgs_205_tariffication_cartographic_polygons_name_add_gin_idx

Revision ID: ac8f1b1f3a60
Revises: d4ac1dd9464d
Create Date: 2026-06-10 13:25:05.359350

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ac8f1b1f3a60'
down_revision: Union[str, Sequence[str], None] = 'd4ac1dd9464d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.create_index('ix_tariffication_cartographic_polygons_name_trgm', 'cartographic_polygons', ['name'], unique=False, schema='tariffication', postgresql_using='gin', postgresql_ops={'name': 'gin_trgm_ops'})

def downgrade() -> None:
    op.drop_index('ix_tariffication_cartographic_polygons_name_trgm', table_name='cartographic_polygons', schema='tariffication')
