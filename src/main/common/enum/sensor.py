from enum import Enum, auto

class SensorStatusEnum(str, Enum):
    DISABLED = "disabled"   # 등록 예정
    ENABLED = "enabled"     # 등록 완료
    ACTIVE = "active"       # 등록 완료 및 데이터 활성화
    INACTIVE = "inactive"   # 등록 완료 및 데이터 비활성화 (3일 이상 데이터가 없는 경우)
    
class SensorTypeEnum(str, Enum):
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    SOUND = "sound"
    MOTION = "motion"
    HEART_RATE = "heartbeat"
    STRESS = "stress"
    SPO2 = "spo2"
    AIR = "air"
    LIGHT = "light"
    APPROACH = "approach"
    CAMERA = "camera"

class SensorDependencyTypeEnum(str, Enum):
    DEVICE = "device"
    IOT = "iot"
