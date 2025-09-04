# config.py
import os
from dotenv import load_dotenv

mode = os.environ.get('MODE', 'dev') # dev, prod

# .env 파일에서 환경 변수 로드
load_dotenv(f".{mode}.env".format(mode=mode))

KAFKA_BROKER_1_URL = os.getenv("KAFKA_BROKER_1_EXT_URL")
KAFKA_BROKER_2_URL = os.getenv("KAFKA_BROKER_2_EXT_URL")
KAFKA_BROKER_3_URL = os.getenv("KAFKA_BROKER_3_EXT_URL")

if mode == 'prod':
    KAFKA_BROKER_1_URL = os.getenv("KAFKA_BROKER_1_INT_URL")
    KAFKA_BROKER_2_URL = os.getenv("KAFKA_BROKER_2_INT_URL")
    KAFKA_BROKER_3_URL = os.getenv("KAFKA_BROKER_3_INT_URL")
    

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL_CHAT = os.getenv("OPENAI_MODEL_CHAT")
OPENAI_MODEL_REPORT = os.getenv("OPENAI_MODEL_REPORT")
OPENAI_MODEL_REASONING = os.getenv("OPENAI_MODEL_REASONING")

MAIN_DB_HOST = os.environ.get('MAIN_DB_HOST', 'localhost')
MAIN_DB_PORT = os.environ.get('MAIN_DB_PORT', 35432)
MAIN_DB_USER = os.environ.get('MAIN_DB_USER', 'deepcare')
MAIN_DB_PASSWORD = os.environ.get('MAIN_DB_PASSWORD')
MAIN_DB_NAME = os.environ.get('MAIN_DB_NAME', 'deepcare')

APP_HOST = os.environ.get('APP_HOST', 'localhost')
APP_PORT = os.environ.get('APP_PORT', 8000)

# InfluxDB 관련 환경 변수
INFLUXDB_URL = os.getenv("INFLUXDB_URL", "http://deepcare-influxdb:8086")
INFLUXDB_TOKEN = os.getenv("DOCKER_INFLUXDB_INIT_ADMIN_TOKEN")
INFLUXDB_ORG = os.getenv("DOCKER_INFLUXDB_INIT_ORG")
INFLUXDB_BUCKET = os.getenv("DOCKER_INFLUXDB_INIT_BUCKET")

# 기상청 단기 예보
WEATHER_API_URL = os.getenv("WEATHER_API_URL")
WEATHER_SERVICE_KEY_ENCODE = os.getenv("WEATHER_SERVICE_KEY_ENCODE")
WEATHER_SERVICE_KEY_DECODE = os.getenv("WEATHER_SERVICE_KEY_DECODE")

KAKAO_CLIENT_ID = os.getenv("KAKAO_CLIENT_ID")
KAKAO_REDIRECT_URI = os.getenv("KAKAO_REDIRECT_URI")