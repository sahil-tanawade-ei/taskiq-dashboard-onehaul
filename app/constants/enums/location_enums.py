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
