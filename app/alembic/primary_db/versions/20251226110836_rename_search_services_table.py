"""rename search services table

Revision ID: 58489ba466e5
Revises: 51894c6274c8
Create Date: 2025-12-26 11:08:36.258164

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '58489ba466e5'
down_revision: Union[str, None] = '51894c6274c8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.rename_table(
        "search_port_and_terminal_charges_services",
        "search_port_and_terminal_services",
    )

    op.rename_table(
        "search_documentation_and_admin_charges_services",
        "search_document_and_admin_services",
    )


def downgrade():
    op.rename_table(
        "search_port_and_terminal_services",
        "search_port_and_terminal_charges_services",
    )

    op.rename_table(
        "search_document_and_admin_services",
        "search_documentation_and_admin_charges_services",
    )