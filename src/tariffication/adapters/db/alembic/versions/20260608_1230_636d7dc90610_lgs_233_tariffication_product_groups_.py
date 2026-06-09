"""lgs_233_tariffication_product_groups_name_add_gin_idx

Revision ID: 636d7dc90610
Revises: 0c8bec420829
Create Date: 2026-06-08 12:30:50.679286

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '636d7dc90610'
down_revision: Union[str, Sequence[str], None] = '0c8bec420829'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.create_index('ix_tariffication_product_groups_name_trgm', 'product_groups', ['name'], unique=False, schema='tariffication', postgresql_using='gin', postgresql_ops={'name': 'gin_trgm_ops'})

def downgrade() -> None:
    op.drop_index('ix_tariffication_product_groups_name_trgm', table_name='product_groups', schema='tariffication')
