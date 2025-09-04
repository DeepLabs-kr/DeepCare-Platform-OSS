from enum import Enum, auto

class DeviceStatusEnum(str, Enum):
    DISABLED = "disabled"   # 등록 예정
    ENABLED = "enabled"     # 등록 완료
    ACTIVE = "active"       # 등록 완료 및 데이터 활성화
    INACTIVE = "inactive"   # 등록 완료 및 데이터 비활성화 (3일 이상 데이터가 없는 경우)
    ERROR = "error"         # 오류 발생
    MAINTENANCE = "maintenance" # 정기 점검 중
    UPGRADING = "upgrading" # 업그레이드 중
    OFFLINE = "offline"     # 오프라인 상태
    
