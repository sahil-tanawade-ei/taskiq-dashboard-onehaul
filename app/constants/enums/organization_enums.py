from enum import Enum


class OrganizationState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class OrganizationPersonaType(Enum):
    SELLER = 'seller'
    BUYER = 'buyer'


class OrganizationPersonaState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class OrganizationUserState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'
