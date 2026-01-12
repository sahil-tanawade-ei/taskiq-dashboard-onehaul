from enum import Enum


class OrganizationState(Enum):
    DRAFT = 'draft'
    ACTIVE = 'active'
    INACTIVE = 'inactive'
    BLOCKED = 'blocked'
    BLACKLISTED = 'blacklisted'


class OrganizationPersonaState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'
    BLOCKED = 'blocked'


class OrganizationUserState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class OrganizationStakeholderState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class OrganizationVerificationState(Enum):
    PENDING = 'pending'
    VERIFIED = 'verified'
    REJECTED = 'rejected'


class OrganizationKycState(Enum):
    PENDING = 'pending'
    VERIFIED = 'verified'
    UNVERIFIED = 'unverified'
    REJECTED = 'rejected'


class OrganizationActivationState(Enum):
    ACTIVE = 'active'
    PENDING = 'pending'
    REJECTED = 'rejected'


class OrganizationDocumentVerificationState(Enum):
    PENDING = 'pending'
    VERIFIED = 'verified'
    UNVERIFIED = 'unverified'
    REJECTED = 'rejected'


class WorkScope(Enum):
    OWNER_DIRECTOR = 'owner_director'
    FINANCE_MANAGER = 'finance_manager'
    MARKETING_SALES = 'marketing_sales'
    PROCUREMENT_PURCHASING_MANAGER = 'procurement_purchasing_manager'
    OPERATIONS_MANAGER = 'operations_manager'
    OTHER = 'other'


class OrganizationPocState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class OrganizationAddressState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class OrganizationAddressPocState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class OrganizationAction(Enum):
    CREATE_ORGANIZATION = 'create_organization'
    CREATE_ORGANIZATION_PERSONA = 'create_organization_persona'
    CREATE_USER = 'create_user'
    CREATE_ORGANIZATION_USER = "create_organization_user"
    REACTIVATE_ORGANIZATION_USER = "reactivate_organization_user"


class OrganizationPersonaType(Enum):
    SELLER = 'seller'
    BUYER = 'buyer'


class OrganizationStakeholderMappedTo(Enum):
    USER = 'user'
    ACCOUNT = 'account'


class OrganizationStakeholderType(Enum):
    CREDIT_CONTROLLER = 'credit_controller'
    SALES_AGENT = 'sales_agent'
    OPERATIONS_DOCS = 'operations_docs'
    OPERATIONS_BOOKINGS = 'operations_bookings'
    SALES_SUPPORT = 'sales_support'


class OrganizationStakeholderTypeGroup(Enum):
    SALES_STAKEHOLDERS = [OrganizationStakeholderType.SALES_AGENT.value, OrganizationStakeholderType.SALES_SUPPORT.value]
    OPERATIONS_STAKEHOLDERS = [OrganizationStakeholderType.OPERATIONS_DOCS.value, OrganizationStakeholderType.OPERATIONS_BOOKINGS.value]
    CREDIT_CONTROLLER_STAKEHOLDERS = [OrganizationStakeholderType.CREDIT_CONTROLLER.value]


class OrganizationDocumentSourceType(Enum):
    ORGANIZATION_PERSONA = 'organization_persona'
    ORGANIZATION_ADDRESS = 'organization_address'


class OrganizationBusinessType(Enum):
    PRIVATE_LIMITED = 'private_limited'
    PUBLIC_COMPANY = 'public_company'
    LLP = 'llp'
    PROPRIETORSHIP = 'proprietorship'


class OrganizationAddressType(Enum):
    REGISTERED_OFFICE = 'registered_office'
    BILLING = 'billing'
    SHIPPING = 'shipping'
    WAREHOUSE_STORAGE_LOCATION = 'warehouse_storage_location'
    FACTORY_PLANT_LOCATION = 'factory_plant_location'
    BRANCH_OFFICE = 'branch_office'


class OrganizationDocumentCategory(Enum):
    LEGAL_PROOF = 'legal_proof'
    BILLING_ADDRESS = 'billing_address'
    SHIPPING_ADDRESS = 'shipping_address'
    SEZ_PROOF = 'sez_proof'
    OTHER = 'other'


class OrganizationDocumentType(Enum):
    PDF = 'pdf'
    APPLICATION_PDF = 'application/pdf'
    JPEG = 'jpeg'
    DOC = 'doc'
    DOCX = 'docx'

class OrganizationDocumentState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class OrganizationAddressState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class OrganizationStakeholderMappedTo(Enum):
    USER = 'user'
    ACCOUNT = 'account'