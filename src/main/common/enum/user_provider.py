from enum import Enum, auto

class UserProviderEnum(str, Enum):
    GOOGLE = "google"   # 구글
    KAKAO = "kakao"   # 카카오
    NAVER = "naver"   # 네이버
