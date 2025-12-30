"""change_column_type_in_checkout_sea_fcl_freight_services

Revision ID: cbf1151ad145
Revises: 42d1c27f3cf1
Create Date: 2025-12-28 02:09:02.139309
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "cbf1151ad145"
down_revision: Union[str, None] = '52254f370025'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Drop the existing column (VARCHAR)
    op.drop_column(
        "checkout_sea_fcl_freight_services",
        "movement_via_location_ids",
    )

    # 2. Add the column back as INTEGER[]
    op.add_column(
        "checkout_sea_fcl_freight_services",
        sa.Column(
            "movement_via_location_ids",
            postgresql.ARRAY(sa.Integer()),
            nullable=True,
        ),
    )


def downgrade() -> None:
    # 1. Drop the INTEGER[] column
    op.drop_column(
        "checkout_sea_fcl_freight_services",
        "movement_via_location_ids",
    )

    # 2. Add the column back as VARCHAR
    op.add_column(
        "checkout_sea_fcl_freight_services",
        sa.Column(
            "movement_via_location_ids",
            sa.VARCHAR(),
            nullable=True,
        ),
    )
