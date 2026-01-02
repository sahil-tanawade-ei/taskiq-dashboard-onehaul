from enum import Enum

from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import HaulageLegs, SeaFclFreightRateServiceApplicableAt


class SearchSeaFclFreightRouteState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class SearchSeaFclFreightServiceState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'

class SearchSeaFclFreightCardsState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'

class RateSourceType(Enum):
    RMS = 'rms'


class SearchSeaFclFreightOneAssistState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'

class SearchSeaFclFreightRoutesOrder(Enum):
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

    SEA_FCL_FREIGHT = f"{ServiceType.SEA_FCL_FREIGHT.value}"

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