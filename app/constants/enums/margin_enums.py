from enum import Enum


class ServiceType(Enum):
    SEA_FCL_FREIGHT = "sea_fcl_freight"
    HAULAGE_FREIGHT = "haulage_freight"


class MarginType(Enum):
    BASE = "base"
    GENERAL = "general"
    DEMAND = "demand"


class MarginApplicability(Enum):
    OVERRIDE = "override"
    CUSTOM = "custom"
    FALLBACK = "fallback"


# Margin priority order - higher priority first
# Change the sequence here to change the priority order
MARGIN_APPLICABILITY_PRIORITY = [
    MarginApplicability.OVERRIDE,
    MarginApplicability.CUSTOM,
    MarginApplicability.FALLBACK,
]


class MarginState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"


class MarginAttributeState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"


class MarginAttributeValueState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"


class MarginSlabState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"


class MarginSlabType(Enum):
    FLAT = "flat"
    TIER = "tier"


class MarginSlabUnit(Enum):
    PER_CONTAINER = "per_container"
    SHIPMENT_TOTAL = "shipment_total"
    PRIMARY_SERVICE_TOTAL = "primary_service_total"


class MarginSlabMarginType(Enum):
    PERCENTAGE = "percentage"
    ABSOLUTE_VALUE = "absolute_value"


class MarginRuleSource(Enum):
    MANUAL = "manual"
    TIER = "tier"


class ValueStructure(Enum):
    FLAT = "flat"
    TIERED = "tiered"


class TierBasis(Enum):
    SHIPMENT_TOTAL = "shipment_total"
    VOLUME = "volume"
    PRIMARY_SERVICE_TOTAL = "primary_service_total"


class ValueExpression(Enum):
    PERCENTAGE = "percentage"
    ABSOLUTE_VALUE = "absolute_value"


class PercentageBase(Enum):
    PRIMARY_SERVICE_TOTAL = "primary_service_total"
    PRIMARY_SERVICE_UNIT = "primary_service_unit"
    SHIPMENT_TOTAL = "shipment_total"


class ApplicableServices(Enum):
    PRIMARY_SERVICE = "primary_service"
    ALL_SERVICES = "all_services"


class DistributionMethod(Enum):
    EQUAL = "equal"
    WEIGHTED = "weighted"


class RateType(Enum):
    GENERAL = "general"
