from enum import Enum


class TenantOperatorState(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class OperatorType(Enum):
    AIRLINE = "airline"
    SHIPPING_LINE = "shipping_line"
