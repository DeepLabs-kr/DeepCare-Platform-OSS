from enum import Enum, auto

class UserRoleEnum(str, Enum):
    GUARDIAN = "guardian"     # 법정 보호자
    CAREGIVER = "caregiver"   # 돌봄 제공자
    ELDERLY = "elderly"       # 노인
