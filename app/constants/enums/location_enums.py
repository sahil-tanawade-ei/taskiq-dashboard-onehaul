import enum


class CreateCluster(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DRAFT = "draft"
    DRAFT_DELETE = "draft_delete"

class ClusterTypes(enum.Enum):
    HAULAGE_ZONES = "haulage_zones"
    OTHERS = "others"

class ClusterLocationTypes(enum.Enum):
    ICD = "icd"
    SEAPORT = "seaport"
    POSTAL_CODE = "postal_code"
    
class ClusterMapping(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DRAFT = "draft"
    DRAFT_DELETE = "draft_delete"
    
class ClusterMappingSessionType(enum.Enum):
    INITIAL = "initial"
    VALIDATION = "in_validation"
    REVIEW = "in_review"
    IMPORT = "in_import"
    COMPLETED = "completed"
    
class ClusterMappingSessionDataFormat(enum.Enum):
    JSON = "json"
    CSV = "csv"
    
class ClusterMappingSessionState(enum.Enum):
    INACTIVE = "inactive"
    ACTIVE = "active"
    IN_PROGRESS = "in_progress"
    FAILED = "failed"

class ClusterViewMode(enum.Enum):
    VIEW = "view"
    EDIT = "edit"
    
class CreateClusterMethod(enum.Enum):
    BULK = "bulk"
    MANUAL = "manual"
    
class PostalCodeHeaders(enum.Enum):
    PLACE_NAME = "place name"
    UNLO_CODE = "unlo code"
    POSTAL_CODE = "postal code"
    
class SeaportHeaders(enum.Enum):
    PLACE_NAME = "place name"
    UNLO_CODE = "unlo code"
    POSTAL_CODE = "postal code"
    
class ICDHeaders(enum.Enum):
    PLACE_NAME = "place name"
    UNLO_CODE = "unlo code"
    POSTAL_CODE = "postal code"


