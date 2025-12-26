from enum import Enum

from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType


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
    ORIGIN = str(ChargeCodeApplicability.ORIGIN.value)
    DESTINATION = str(ChargeCodeApplicability.DESTINATION.value)
    BOTH = str(ChargeCodeApplicability.BOTH.value)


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


class HaulageLegs(Enum):
    LEG1 = "l1"
    LEG2 = "l2"


class SeaFclFreightRateServiceOrdering(Enum):
    SEA_FCL_FREIGHT = f"{ServiceType.SEA_FCL_FREIGHT.value}"
    ORIGIN_HAULAGE_FREIGHT_L1 = (
        f"{SeaFclFreightRateServiceApplicableAt.ORIGIN.value}-"
        f"{ServiceType.HAULAGE_FREIGHT.value}-"
        f"{HaulageLegs.LEG1.value}"
    )
    ORIGIN_HAULAGE_FREIGHT_L2 = (
        f"{SeaFclFreightRateServiceApplicableAt.ORIGIN.value}-"
        f"{ServiceType.HAULAGE_FREIGHT.value}-"
        f"{HaulageLegs.LEG2.value}"
    )
    ORIGIN_DOCUMENT_AND_ADMIN = (
        f"{SeaFclFreightRateServiceApplicableAt.ORIGIN.value}-"
        f"{ServiceType.DOCUMENTS_AND_ADMIN.value}"
    )
    ORIGIN_PORT_AND_TERMINAL = (
        f"{SeaFclFreightRateServiceApplicableAt.ORIGIN.value}-"
        f"{ServiceType.PORT_AND_TERMINAL.value}"
    )
    DESTINATION_PORT_AND_TERMINAL = (
        f"{SeaFclFreightRateServiceApplicableAt.DESTINATION.value}-"
        f"{ServiceType.PORT_AND_TERMINAL.value}"
    )
    DESTINATION_DOCUMENT_AND_ADMIN = (
        f"{SeaFclFreightRateServiceApplicableAt.DESTINATION.value}-"
        f"{ServiceType.DOCUMENTS_AND_ADMIN.value}"
    )
    DESTINATION_HAULAGE_FREIGHT_L2 = (
        f"{SeaFclFreightRateServiceApplicableAt.DESTINATION.value}-"
        f"{ServiceType.HAULAGE_FREIGHT.value}-"
        f"{HaulageLegs.LEG2.value}"
    )
    DESTINATION_HAULAGE_FREIGHT_L1 = (
        f"{SeaFclFreightRateServiceApplicableAt.DESTINATION.value}-"
        f"{ServiceType.HAULAGE_FREIGHT.value}-"
        f"{HaulageLegs.LEG1.value}"
    )
