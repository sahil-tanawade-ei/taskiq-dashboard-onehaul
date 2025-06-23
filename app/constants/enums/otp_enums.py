import enum


class ContactType(enum.Enum):
    EMAIL = "email"
    MOBILE = "mobile"


class Purpose(enum.Enum):
    REGISTRATION = "registration"
    LOGIN = "login"
    PASSWORD_RESET = "password_reset"
    OTHER = "other"
