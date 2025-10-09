import enum


class CreateCluster(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DRAFT = "draft"

class ClusterTypes(enum.Enum):
    HAULAGE_ZONES = "haulage_zones"
    OTHERS = "others"

class ClusterLocationTypes(enum.Enum):
    ICD = "ICD"
    SEAPORT = "seaport"
    POSTAL_CODE = "postal_code"