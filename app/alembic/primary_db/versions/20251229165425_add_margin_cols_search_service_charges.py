"""add margin cols search_service_charges

Revision ID: 31b4549f289b
Revises: 278cf5789019
Create Date: 2025-12-29 16:54:25.249636

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '31b4549f289b'
down_revision: Union[str, None] = '8c2669b41550'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('search_sea_fcl_freight_rate_cards', sa.Column('base_margin_attributes', postgresql.JSONB(astext_type=sa.Text()), nullable=False))
    op.add_column('search_sea_fcl_freight_rate_cards', sa.Column('general_margin_attributes', postgresql.JSONB(astext_type=sa.Text()), nullable=False))
    op.add_column('search_sea_fcl_freight_rate_cards', sa.Column('exchange_rates', postgresql.JSONB(astext_type=sa.Text()), nullable=False))

    op.add_column('search_service_charges', sa.Column('buy_price_currency', sa.String(), nullable=False))
    op.add_column('search_service_charges', sa.Column('buy_price', sa.Float(), nullable=False))
    op.add_column('search_service_charges', sa.Column('base_margin', sa.Float(), nullable=False))
    op.add_column('search_service_charges', sa.Column('base_margin_currency', sa.String(), nullable=True))
    op.add_column('search_service_charges', sa.Column('general_margin', sa.Float(), nullable=False))
    op.add_column('search_service_charges', sa.Column('general_margin_currency', sa.String(), nullable=True))
    op.add_column('search_service_charges', sa.Column('demand_margin', sa.Float(), nullable=False))
    op.add_column('search_service_charges', sa.Column('demand_margin_currency', sa.String(), nullable=True))
    op.add_column('search_service_charges', sa.Column('exchange_rate_delta_amount', sa.Float(), nullable=True))
   

def downgrade() -> None:
    """Downgrade schema."""

    op.drop_column('search_service_charges', 'exchange_rate_delta_amount')
    op.drop_column('search_service_charges', 'demand_margin_currency')
    op.drop_column('search_service_charges', 'demand_margin')
    op.drop_column('search_service_charges', 'general_margin_currency')
    op.drop_column('search_service_charges', 'general_margin')
    op.drop_column('search_service_charges', 'base_margin_currency')
    op.drop_column('search_service_charges', 'base_margin')
    op.drop_column('search_service_charges', 'buy_price')
    op.drop_column('search_service_charges', 'buy_price_currency')
    op.alter_column('search_sea_fcl_freight_routes', 'sequence',
               existing_type=sa.INTEGER(),
               nullable=True)
    op.drop_column('search_sea_fcl_freight_rate_cards', 'exchange_rates')
    op.drop_column('search_sea_fcl_freight_rate_cards', 'general_margin_attributes')
    op.drop_column('search_sea_fcl_freight_rate_cards', 'base_margin_attributes')
       # ### end Alembic commands ###
