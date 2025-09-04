from sqlalchemy import Column, Integer, String, Float, DateTime
from .base import Base

class WeatherMeta(Base):
    __tablename__ = "weather_meta"
    addr_code = Column(String(20), primary_key=True)
    addr_1 = Column(String(50))
    addr_2 = Column(String(50))
    addr_3 = Column(String(50))
    grid_x = Column(Integer)
    grid_y = Column(Integer)
    lon_deg = Column(Float)
    lon_min = Column(Float)
    lon_sec = Column(Float)
    lat_deg = Column(Float)
    lat_min = Column(Float)
    lat_sec = Column(Float)
    lon_sec_100 = Column(Float)
    lat_sec_100 = Column(Float)
    created_at = Column(DateTime)
    updated_at = Column(DateTime) 