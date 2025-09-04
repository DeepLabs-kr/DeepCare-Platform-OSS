import os, requests, json
import pandas as pd
from datetime import datetime, UTC, timedelta
from sqlalchemy.orm import Session
from infra.postgres import weather_meta as weather_meta_repository
from infra.postgres import base as database
from models.device import DeviceWeather
from config import WEATHER_API_URL, WEATHER_SERVICE_KEY_ENCODE, WEATHER_SERVICE_KEY_DECODE, mode
from sqlalchemy import func
from zoneinfo import ZoneInfo
import logging
logger = logging.getLogger(__name__)

class EmergencyService:
    def __init__(self, db: Session = None):
        self.db = db or next(database.get_db())
        
   
    def get_emergency_msg_by_latlon(self, latitude: float, longitude: float) -> str:
        # 가장 가까운 행 찾기 (유클리드 거리)
        closest = (
            self.db.query(weather_meta_repository.WeatherMeta)
            .order_by(
                func.pow(weather_meta_repository.WeatherMeta.lat_sec_100 - latitude, 2) +
                func.pow(weather_meta_repository.WeatherMeta.lon_sec_100 - longitude, 2)
            )
            .first()
        )
        if not closest:
            raise Exception("No matching address found in weather_meta")
        addr = ""
        if closest.addr_1 != 'nan':
            addr += f"{closest.addr_1}"
        if closest.addr_2 != 'nan':
            addr += f" {closest.addr_2}"
        if closest.addr_3 != 'nan':
            addr += f" {closest.addr_3}"
        return addr
    # TODO: 재난 문자 API 연동
    def get_emergency_msg(self, latitude: float, longitude: float) -> DeviceWeather:
        import urllib3
        import ssl

        # SSL 경고 무시 (테스트용)
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

        # TLS 1.2 컨텍스트 생성
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.set_ciphers('DEFAULT@SECLEVEL=1')  # 일부 서버에서 필요
        ctx.options |= ssl.OP_NO_TLSv1 | ssl.OP_NO_TLSv1_1  # TLS 1.0/1.1 비활성화

        http = urllib3.PoolManager(cert_reqs='CERT_NONE', ssl_context=ctx)
        url = f"{WEATHER_API_URL}/getUltraSrtFcst?" # 초단기예보
        service_key = WEATHER_SERVICE_KEY_ENCODE
        pageNo = 1
        numOfRows = 100
        dataType = "JSON"
        now = datetime.now(ZoneInfo("Asia/Seoul"))
        thirty_min_ago = now - timedelta(minutes=30)
        base_date = thirty_min_ago.strftime("%Y%m%d")
        base_time = thirty_min_ago.strftime("%H")+"00"
        nx, ny = self.get_grid_by_latlon(latitude, longitude)
        url += f"serviceKey={service_key}&pageNo={pageNo}&numOfRows={numOfRows}&dataType={dataType}&base_date={base_date}&base_time={base_time}&nx={nx}&ny={ny}"
        response = http.request("GET", url)
        print(f"[GET] {url}")
        res = dict(json.loads(response.data.decode('utf-8')))
        if res['response']['header']['resultCode'] == '03':
            raise Exception("No matching address found in weather_meta")
        items = res['response']['body']['items']['item']
        weather = DeviceWeather()
        weather.base_date = base_date
        weather.base_time = base_time
        weather.address = self.get_address_by_latlon(latitude, longitude)
        for item in items:
            item_category = str(item['category'])
            if item_category == 'T1H': #온도
                weather.temperature = item['fcstValue']
            elif item_category == 'REH': #습도
                weather.humidity = item['fcstValue']
            elif item_category == 'WSD': #풍속
                weather.wind_speed = item['fcstValue']
                weather.set_wind_speed_by_code(item['fcstValue'])
            elif item_category == 'VEC': #풍향
                weather.wind_direction = item['fcstValue']
                weather.set_wind_direction_by_code(item['fcstValue'])
            elif item_category == 'PTY': #강수형태
                weather.rain = item['fcstValue']
                weather.set_rain_by_code(item['fcstValue'])
            elif item_category == 'RN1': #강수량
                weather.rain_amount = item['fcstValue']
            elif item_category == 'SKY': #날씨
                weather.weather = item['fcstValue']
                weather.set_weather_by_code(item['fcstValue'])
        return weather
    
    def get_grid_by_latlon(self, latitude: float, longitude: float) -> tuple:
        closest = (
            self.db.query(weather_meta_repository.WeatherMeta)
            .order_by(
                func.pow(weather_meta_repository.WeatherMeta.lat_sec_100 - latitude, 2) +
                func.pow(weather_meta_repository.WeatherMeta.lon_sec_100 - longitude, 2)
            )
            .first()
        )
        return closest.grid_x, closest.grid_y