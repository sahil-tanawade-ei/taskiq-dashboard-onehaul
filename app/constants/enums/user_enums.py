import enum


class UserState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    INVITED = "invited"


class ResetPasswordTokenExpiration(enum.Enum):
    SHORT = 30
    MEDIUM = 60
    LONG = 1440
