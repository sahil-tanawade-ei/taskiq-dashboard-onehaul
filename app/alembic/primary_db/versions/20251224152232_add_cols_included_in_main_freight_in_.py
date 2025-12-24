"""add cols included in main freight in additiona;l services 

Revision ID: 61ca4399b460
Revises: 5acc09580ec0
Create Date: 2025-12-24 15:22:32.525605

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '61ca4399b460'
down_revision: Union[str, None] = '5acc09580ec0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.add_column('search_documentation_and_admin_charges_services', sa.Column('included_in_primary_service', sa.Boolean(), nullable=True))
    op.add_column('search_haulage_fcl_freight_services', sa.Column('included_in_primary_service', sa.Boolean(), nullable=True))
    op.add_column('search_port_and_terminal_charges_services', sa.Column('included_in_primary_service', sa.Boolean(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_column('search_port_and_terminal_charges_services', 'included_in_primary_service')
    op.drop_column('search_haulage_fcl_freight_services', 'included_in_primary_service')
    op.drop_column('search_documentation_and_admin_charges_services', 'included_in_primary_service')
  