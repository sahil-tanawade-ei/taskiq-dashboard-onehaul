from enum import Enum

class OrganizationState(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'

class PersonaType(str,Enum):
    SELLER = 'seller'
    BUYER = 'buyer'