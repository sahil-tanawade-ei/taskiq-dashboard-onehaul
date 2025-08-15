from parso.python.tree import String
from sqlalchemy import Table, Column, Boolean, DateTime, text, Integer

from app.extensions.base_model_mixin import PrimaryDbBaseModel, BasePrimary
from utility_app.services.operators.models.operator_shipping_line import OperatorShippingLine

def clone_column(col: Column) -> Column:
    return Column(
        col.name,
        col.type,
        primary_key=col.primary_key,
        nullable=col.nullable,
        unique=col.unique,
        index=col.index,
        default=col.default,
        server_default=col.server_default,
        onupdate=col.onupdate,
        server_onupdate=col.server_onupdate,
        autoincrement=col.autoincrement,
        doc=col.doc,
    )

cloned_columns = [clone_column(col) for col in OperatorShippingLine.__table__.columns]

# 🟨 Add soft-delete & timestamp columns
extra_columns = [
    Column("is_deleted", Boolean, default=False, server_default=text("false"), nullable=False, index=True),
    Column("deleted_at", DateTime(timezone=True), nullable=True),
    Column("utility_operator_shipping_line_id", Integer ,nullable=True, index=True)]

# Define table
tenant_operator_shipping_lines_table = Table(
    "tenant_operator_shipping_lines",
    BasePrimary.metadata,
    *(cloned_columns + extra_columns),
    extend_existing=True,
)

# Bind table to model
class TenantOperatorShippingLine(PrimaryDbBaseModel):
    __table__ = tenant_operator_shipping_lines_table
