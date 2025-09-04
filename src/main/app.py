from fastapi import FastAPI
from fastapi.responses import FileResponse
from starlette.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from routers.chat import chat_router
from routers.report import report_router
from routers.sensor import sensor_router
from routers.device import device_router
from routers.user import user_router
from routers.login import login_router
from routers.event import event_router
from config import APP_HOST, APP_PORT
from infra.influx.base import InfluxBase
from infra.postgres.base import init_db
from services.weather_service import WeatherService
import asyncio
from log_config import setup_logging

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    setup_logging()
    InfluxBase.init()
    init_db()  # 데이터베이스 테이블 초기화
    
    # Weather meta 데이터 로드
    weather_service = WeatherService()
    weather_service.load_initial_data()
    
    yield
    # Shutdown
    InfluxBase.close()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(device_router)
app.include_router(sensor_router)
app.include_router(chat_router)
app.include_router(report_router)
app.include_router(user_router)
app.include_router(login_router)
app.include_router(event_router)
# Setting WebRTC Server
from routers.webrtc import socket_app
app.mount("/ws", socket_app)  

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=APP_HOST, port=int(APP_PORT))