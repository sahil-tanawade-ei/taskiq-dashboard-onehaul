from enum import Enum

class ServiceType(Enum):
    SEA_FCL_FREIGHT = "Sea Fcl freight"
    HAULAGE_FREIGHT = "Haulage freight"


class MarginType(Enum):
    BASE = "base"
    GENERAL = "general"
    DEMAND = "demand"


class MarginApplicability(Enum):
    OVERRIDE = "override"
    CUSTOM = "custom"
    FALLBACK = "fallback"


class MarginState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"


class MarginAttributeState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"


class MarginAttributeValueState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"


class MarginSlabState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"


class MarginSlabType(Enum):
    FLAT = "flat"
    SLAB = "slab"


class MarginSlabUnit(Enum):
    CONTAINER = "container"
    KG = "kg"


class MarginSlabMarginType(Enum):
    PERCENTAGE = "percentage"
    ABSOLUTE = "absolute"


class MarginRuleSource(Enum):
    MANUAL = "manual"
    TIER = "tier"


class ValueStructure(Enum):
    FLAT = "Flat"
    TIERED = "Tiered"


class TierBasis(Enum):
    SHIPMENT_TOTAL = "Shipment Total"
    VOLUME = "Volume"
    PRIMARY_SERVICE_TOTAL = "Primary Service Total"


class ValueExpression(Enum):
    PERCENTAGE = "Percentage"
    ABSOLUTE_VALUE = "Absolute Value"


class PercentageBase(Enum):
    PRIMARY_SERVICE_TOTAL = "Primary Service Total"
    PRIMARY_SERVICE_UNIT = "Primary Service Unit"
    SHIPMENT_TOTAL = "Shipment Total"


class ApplicableServices(Enum):
    PRIMARY_SERVICE = "Primary Service"
    ALL_SERVICES = "All Services"


class DistributionMethod(Enum):
    EQUAL = "equal"
    WEIGHTED = "weighted"
