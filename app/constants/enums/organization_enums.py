from enum import Enum


class OrganizationState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'


class PersonaType(Enum):
    SELLER = 'seller'
    BUYER = 'buyer'
