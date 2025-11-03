from enum import Enum


class RateAdditionMode(Enum):
    QUICK_ADD = "quick_add"
    BULK_ADD = "bulk_add"
    MANUAL_BULK_ADD = "manual_bulk_add"
    SHEET_UPLOAD = "sheet_upload"
    SL_INTEGRATION = "sl_integration"


class RateSource(Enum):
    CONTRACT = "contract"
    QUOTATION = "quotation"


class RateDetailState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"


class RateDocumentState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"


class RateDocumentType(Enum):
    RATE_SOURCE_PROOF = "rate_source_proof"
    RATE_REFERENCE_DOCUMENT = "rate_reference_document"
    RATE_BULK_ADD_SHEET = "rate_bulk_add_sheet"


class SeaFclFreightRateMovementType(Enum):
    DIRECT = "direct_shipment"
    TRANS = "trans_shipment"


class SeaFclFreightRateValidityBasis(Enum):
    SAILING = "sailing"
    GATE_IN = "gate_in"
    BOOKING_DATE = "booking_date"


class SeaFclFreightRateState(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    DRAFT_INACTIVE = "draft_inactive"
    REVIEWED = "reviewed"


class SeaFclFreightRateChargeState(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class SeaFclFreightRateFreeDaysType(Enum):
    SPLIT = "split"
    COMBINED = "combined"


class SeaFclFreightRateTransportationMode(Enum):
    ROAD = "road"
    RAIL = "rail"
    BARGE = "barge"
    TRAILER = "trailer"


class SeaFclFreightRateVersionState(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class SeaFclFreightRateServiceState(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class SeaFclFreightRateServicePaymentTerm(Enum):
    PREPAID = "prepaid"
    COLLECT = "collect"


class SeaFclFreightRateServiceApplicableAt(Enum):
    ORIGIN = "origin"
    DESTINATION = "destination"
    NOT_SPECIFIED = "not_specified"
    AS_FREIGHT = "as_freight"


class SeaFclFreightRateServiceRateSourceType(Enum):
    MANUAL_INPUT = "manual_input"
    INCLUDED_IN_FREIGHT = "included_in_sea_fcl_freight"
    LINKED_SHEET = "linked_sheet"


class RateOneAssistMovementTerm(Enum):
    EXW = "EXW"
    FCA = "FCA"
    CPT = "CPT"
    CIP = "CIP"
    DAP = "DAP"
    DPU = "DPU"
    DDP = "DDP"


class RateDetailSessionSessionType(Enum):
    INITIAL = "initial"
    VALIDATION = "in_validation"
    REVIEW = "in_review"
    IMPORT = "in_import"
    COMPLETED = "completed"


class RateDetailSessionState(Enum):
    INACTIVE = "inactive"
    ACTIVE = "active"
    IN_PROGRESS = "in_progress"
    FAILED = "failed"


class RateDetailSessionDataFormat(Enum):
    JSON = "json"
    CSV = "csv"


class RateConflictResourceType(Enum):
    SEA_FCL_FREIGHT = "sea_fcl_freight"


class RateConflictConflictType(Enum):
    OVERLAPPING_VALIDITY = "overlapping_validity"
    AS_VERSION = "as_version"


class TripType(Enum):
    ONE_WAY = "one_way"
    ROUND_TRIP = "round_trip"


class RmsDataMatchingResultState(Enum):
    MATCHED = "matched"
    NOT_FOUND = "not_found"


class RmsDataMatchingResultEntityType(Enum):
    LOCATION = "location"
    CONTAINER = "container"
    CURRENCY = "currency"


class RateProcessingRedisKeys(Enum):
    RATES_PROCESSING_COUNT = "rates_processing_count"
