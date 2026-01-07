import enum


class CheckoutType(enum.Enum):
    SINGLE = "single"
    MULTI = "multi"


class CheckoutSourceType(enum.Enum):
    SEARCH = "search"
    SEA_FCL_RATE_CARD = "sea_fcl_freight_rate_card"
    CONTRACT = "contract"


class CheckoutState(enum.Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    INACTIVE = "inactive"


class CheckoutSeaFclFreightState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class CheckoutHaulageFclFreightServiceState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class CheckoutDocumentAndAdminServiceState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class CheckoutPortAndTerminalServiceState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class CheckoutServiceChargeState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class CheckoutRouteState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class CheckoutRouteServiceScope(enum.Enum):
    ROUTE = "route"
    POINT = "point"


class CheckoutExpireAt(enum.Enum):
    expire_at_in_days = 7
    expire_at_in_hours = 12


class CheckoutDefaultCurrency(enum.Enum):
    USD = "USD"


class CheckoutSeaFclFreightServiceCommodityState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class SeaFclFreightCheckoutState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    BOOKED = "booked"
