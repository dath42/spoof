"""rename_cartographic_polygon_related_tables_and_fields

Revision ID: dec3a8ebbccf
Revises: 9d8de21fb450
Create Date: 2026-06-05 10:48:29.268123

"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'dec3a8ebbccf'
down_revision: Union[str, Sequence[str], None] = '9d8de21fb450'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SCHEMA = 'tariffication'


def upgrade() -> None:
    op.alter_column(
        'direction_conditions',
        'geographics_rule_id',
        new_column_name='cartographic_polygon_id',
        schema=SCHEMA,
    )
    op.rename_table('geographics_rule_parents', 'cartographic_polygon_parents', schema=SCHEMA)
    op.rename_table('geographics_rules', 'cartographic_polygons', schema=SCHEMA)
    op.execute(
        f'ALTER INDEX {SCHEMA}.ix_tariffication_geographics_rules_guid '
        f'RENAME TO ix_tariffication_cartographic_polygons_guid'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.direction_conditions '
        f'RENAME CONSTRAINT direction_conditions_geographics_rule_id_fkey '
        f'TO direction_conditions_cartographic_polygon_id_fkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygon_parents '
        f'RENAME CONSTRAINT geographics_rule_parents_parent_id_fkey '
        f'TO cartographic_polygon_parents_parent_id_fkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygon_parents '
        f'RENAME CONSTRAINT geographics_rule_parents_pkey '
        f'TO cartographic_polygon_parents_pkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygons '
        f'RENAME CONSTRAINT geographics_rules_parent_id_fkey '
        f'TO cartographic_polygons_parent_id_fkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygons '
        f'RENAME CONSTRAINT geographics_rules_region_id_fkey '
        f'TO cartographic_polygons_region_id_fkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygons '
        f'RENAME CONSTRAINT geographics_rules_pkey TO cartographic_polygons_pkey'
    )


def downgrade() -> None:
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygons '
        f'RENAME CONSTRAINT cartographic_polygons_pkey TO geographics_rules_pkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygons '
        f'RENAME CONSTRAINT cartographic_polygons_region_id_fkey '
        f'TO geographics_rules_region_id_fkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygons '
        f'RENAME CONSTRAINT cartographic_polygons_parent_id_fkey '
        f'TO geographics_rules_parent_id_fkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygon_parents '
        f'RENAME CONSTRAINT cartographic_polygon_parents_pkey '
        f'TO geographics_rule_parents_pkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.cartographic_polygon_parents '
        f'RENAME CONSTRAINT cartographic_polygon_parents_parent_id_fkey '
        f'TO geographics_rule_parents_parent_id_fkey'
    )
    op.execute(
        f'ALTER TABLE {SCHEMA}.direction_conditions '
        f'RENAME CONSTRAINT direction_conditions_cartographic_polygon_id_fkey '
        f'TO direction_conditions_geographics_rule_id_fkey'
    )
    op.execute(
        f'ALTER INDEX {SCHEMA}.ix_tariffication_cartographic_polygons_guid '
        f'RENAME TO ix_tariffication_geographics_rules_guid'
    )
    op.rename_table('cartographic_polygons', 'geographics_rules', schema=SCHEMA)
    op.rename_table('cartographic_polygon_parents', 'geographics_rule_parents', schema=SCHEMA)
    op.alter_column(
        'direction_conditions',
        'cartographic_polygon_id',
        new_column_name='geographics_rule_id',
        schema=SCHEMA,
    )
