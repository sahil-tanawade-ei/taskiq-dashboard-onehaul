"""Convert allowed_login_methods to text array

Revision ID: c0dea76a72e6
Revises: b6039e7b59cd
Create Date: 2025-06-25 12:11:02.354560

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'c0dea76a72e6'
down_revision: Union[str, None] = 'b6039e7b59cd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        'tenant_users',
        'allowed_login_methods',
        type_=postgresql.ARRAY(sa.Text()),
        postgresql_using="string_to_array(allowed_login_methods, ',')"
    )


def downgrade() -> None:
    op.alter_column(
        'tenant_users',
        'allowed_login_methods',
        type_=sa.String(length=50),
        postgresql_using="array_to_string(allowed_login_methods, ',')"
    )
