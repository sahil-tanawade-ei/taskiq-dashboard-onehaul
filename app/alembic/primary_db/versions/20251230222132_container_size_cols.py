"""container size cols

Revision ID: a0b0674337d6
Revises: 47802a38b9e4
Create Date: 2025-12-30 22:21:32.859855

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'a0b0674337d6'
down_revision: Union[str, None] = '47802a38b9e4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('search_document_and_admin_services', sa.Column('container_size', sa.String(), nullable=False))
    op.add_column('search_haulage_fcl_freight_services', sa.Column('container_size', sa.String(), nullable=False))
    op.add_column('search_port_and_terminal_services', sa.Column('container_size', sa.String(), nullable=False))



def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('search_port_and_terminal_services', 'container_size')
    op.drop_column('search_haulage_fcl_freight_services', 'container_size')
    op.drop_column('search_document_and_admin_services', 'container_size')
