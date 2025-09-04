from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from common.enum.device import DeviceStatusEnum

class DeviceBase(BaseModel):
    type: Optional[str] = 'CareTree'
    token: Optional[str] = None
    version: Optional[str] = None
    firmware: Optional[str] = None
    status: Optional[DeviceStatusEnum] = DeviceStatusEnum.ENABLED
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_active: bool = False

class DeviceCreate(DeviceBase):
    """POST용 DTO (id, created_at 자동 생성)"""
    pass

class DeviceActivate(DeviceBase):
    """Activate용 DTO"""
    name: Optional[str] = None
    user_id: int
    
class DeviceUpdate(BaseModel):
    """PUT/PATCH용 DTO – 부분 업데이트 허용"""
    type: Optional[str] = None
    token: Optional[str] = None
    version: Optional[str] = None
    firmware: Optional[str] = None
    status: Optional[DeviceStatusEnum] = None
    location: Optional[str] = None
    is_active: Optional[bool] = None

class Device(DeviceBase):
    id: int
    name: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class DeviceLocation(BaseModel):
    id: Optional[int] = None
    token: Optional[str] = None
    latitude: float
    longitude: float


class DeviceWeather(BaseModel):
    base_date: Optional[str] = None
    base_time: Optional[str] = None
    address: Optional[str] = None
    weather: Optional[str] = None # 날씨 (1: 맑음, 3: 구름 많음, 3: 비, 4: 눈, 5: 소나기)
    rain: Optional[str] = None # 강수형태 (0: 없음, 1: 비, 2: 비와 눈, 3: 눈)
    temperature: Optional[str] = None # 기온 (℃) - T1H
    humidity: Optional[str] = None # 습도 (%) - REH
    wind_speed: Optional[str] = None # 풍속 (m/s) - WSD
    wind_speed_display: Optional[str] = None # 풍속 (약함 - 4 미만, 약간강함 - 4 이상 9 미만, 강함 - 9 이상 14 미만, 매우강함 - 14 이상)
    wind_direction: Optional[str] = None # 풍향 (N: 북, E: 동, S: 남, W: 서) - VEC
    wind_direction_display: Optional[str] = None # 풍향 (북:0-45, 동:45-135, 남:135-225, 서:225-315, 북:315-360)
    rain_amount: Optional[str] = None # 강수량 (mm) - RN1
    
    def set_weather_by_code(self, code: str): #초단기예보 (SKY)
        if code == '1':
            self.weather = '맑음'
        elif code == '3':
            self.weather = '구름 많음'
        elif code == '4':
            self.weather = '흐림'

    def set_rain_by_code(self, code: str): #초단기예보 (PTY)
        if code == '0':
            self.rain = '없음'
        elif code == '1':
            self.rain = '비'
        elif code == '2':
            self.rain = '비와 눈'
        elif code == '3':
            self.rain = '눈'
    
    def set_wind_speed_by_code(self, code: str):
        if int(code) < 4:
            self.wind_speed_display = '약함'
        elif int(code) < 9:
            self.wind_speed_display = '약간강함'
        elif int(code) < 14:
            self.wind_speed_display = '강함'
        else:
            self.wind_speed_display = '매우강함'
            
    def set_wind_direction_by_code(self, code: str): 
        if int(code) <= 45:
            self.wind_direction_display = '북'
        elif int(code) <= 135:
            self.wind_direction_display = '동'
        elif int(code) <= 225:
            self.wind_direction_display = '남'
        elif int(code) <= 315:
            self.wind_direction_display = '서'
        else:
            self.wind_direction_display = '북'
