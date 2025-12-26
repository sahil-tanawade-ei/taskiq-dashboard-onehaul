from enum import Enum


class SearchState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'
    DRAFT = 'draft'


class SearchType(Enum):
    RFQ = 'rfq'
    SINGLE = 'single'


class SearchSeaFclFreightRequirementState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class SearchServicesChargesState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class LocationPointsType(Enum):
    LOCATION_POINT_1 = 'location_1'
    LOCATION_POINT_2 = 'location_2'
    LOCATION_POINT_3 = 'location_3'


class SearchDocumentState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class SearchDocumentType(Enum):
    QUOTE_REQUIREMENT_PROOF = 'quote_requirement_proof'
