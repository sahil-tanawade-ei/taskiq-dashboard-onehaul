from sqlalchemy import Column, Table, Boolean, text, DateTime, Integer
from sqlalchemy.orm import validates
from utility_app.constants.enums.operator_enums import OperatorType

from app.constants.enums.operator_enums import TenantOperatorState
from app.extensions.base_model_mixin import PrimaryDbBaseModel, BasePrimary

from utility_app.services.operators.models.operator import Operator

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

cloned_columns = [clone_column(col) for col in Operator.__table__.columns]

# 🟨 Add soft-delete & timestamp columns
extra_columns = [
    Column("is_deleted", Boolean, default=False, server_default=text("false"), nullable=False, index=True),
    Column("deleted_at", DateTime(timezone=True), nullable=True),
    Column("utility_operator_id", Integer,  nullable=True, index=True),
]

# Define table
tenant_operators_table = Table(
    "tenant_operators",
    BasePrimary.metadata,
    *(cloned_columns + extra_columns),
    extend_existing=True,
)


class TenantOperator(PrimaryDbBaseModel):
    __table__ = tenant_operators_table

    @validates("state")
    def validate_state(self, key, value):
        if value not in TenantOperatorState._value2member_map_:
            raise ValueError("Invalid state value")
        return value

    @validates("type")
    def validate_type(self, key, value):
        if value not in OperatorType._value2member_map_:
            raise ValueError("Invalid operator type")
        return value
