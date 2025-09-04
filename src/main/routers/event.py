from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from models.event import EventCreate, EventUpdate, EventOut
from services.event_service import EventService
from infra.postgres import base as database
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI

# APScheduler 연동 함수
scheduler = BackgroundScheduler()

def publish_rotation_events_job():
    db = next(database.get_db())
    EventService(db).publish_rotation_events()

scheduler.add_job(publish_rotation_events_job, 'interval', minutes=1)
scheduler.start()

event_router = APIRouter(prefix="/api/event", tags=["event"])

@event_router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: Session = Depends(database.get_db)) -> EventOut:
    return EventService(db).create_event(payload)

@event_router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: int, db: Session = Depends(database.get_db)) -> EventOut:
    return EventService(db).get_event(event_id)

@event_router.get("", response_model=List[EventOut])
def list_events(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)) -> List[EventOut]:
    return EventService(db).list_events(skip, limit)

@event_router.patch("/{event_id}", response_model=EventOut)
def update_event(event_id: int, payload: EventUpdate, db: Session = Depends(database.get_db)) -> EventOut:
    return EventService(db).update_event(event_id, payload)

@event_router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: int, db: Session = Depends(database.get_db)):
    EventService(db).delete_event(event_id)

@event_router.post("/emergency", status_code=status.HTTP_200_OK)
def publish_emergency_event(emergency_data: dict, db: Session = Depends(database.get_db)):
    EventService(db).publish_emergency_event(emergency_data)
    return {"result": "published"}
