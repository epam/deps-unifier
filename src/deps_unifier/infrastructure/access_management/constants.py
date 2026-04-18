from enum import Enum


class AccessModeEnum(str, Enum):
    NONE = "none"
    USER = "user"
    ORGANISATION = "organisation"
