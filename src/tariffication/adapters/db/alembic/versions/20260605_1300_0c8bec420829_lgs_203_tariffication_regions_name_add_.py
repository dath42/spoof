"""lgs_203_tariffication_regions_name_add_gin_idx

Revision ID: 0c8bec420829
Revises: dec3a8ebbccf
Create Date: 2026-06-08 11:34:42.014912

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0c8bec420829'
down_revision: Union[str, Sequence[str], None] = 'dec3a8ebbccf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.create_index('ix_tariffication_regions_name_trgm', 'regions', ['name'], unique=False, schema='tariffication', postgresql_using='gin', postgresql_ops={'name': 'gin_trgm_ops'})


def downgrade() -> None:
    op.drop_index('ix_tariffication_regions_name_trgm', table_name='regions', schema='tariffication')
