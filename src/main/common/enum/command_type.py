from enum import Enum, auto

class CommandTypeEnum(str, Enum):
    EMERGENCY = "emergency"
    CAREGIVER = "caregiver"
    PERIODIC = "periodic"