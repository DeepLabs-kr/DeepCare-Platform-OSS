from sqlalchemy.orm import Session
from datetime import datetime
import json
from models.event import EventCreate, EventUpdate, EventOut, EventType
from infra.postgres import event as event_repository
from common.kafka.produce_command import produce_message
from sqlalchemy import extract

class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

def convert_dict_to_json(data: dict) -> dict:
    """딕셔너리 내의 모든 딕셔너리 타입을 JSON 문자열로 변환"""
    result = {}
    for key, value in data.items():
        if isinstance(value, dict):
            result[key] = json.dumps(value, cls=DateTimeEncoder)
        else:
            result[key] = value
    return result

class EventService:
    def __init__(self, db: Session):
        self.db = db

    def create_event(self, payload: EventCreate) -> EventOut:
        payload_dict = payload.model_dump()
        if 'meta' in payload_dict and isinstance(payload_dict['meta'], dict):
            payload_dict['meta'] = json.dumps(payload_dict['meta'], cls=DateTimeEncoder)
            
        obj = event_repository.Event(
            **payload_dict,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        
        if payload.type != EventType.ROTATION and payload.type != EventType.SCHEDULE and payload.type != EventType.TODO:
            produce_message(key=str(obj.id), value={"type": payload.type, "title": payload.title, "content": payload.content, "start_date": payload.start_date.strftime("%Y-%m-%d"), "end_date": payload.end_date.strftime("%Y-%m-%d")})
        
        # meta 필드를 딕셔너리로 변환
        if obj.meta:
            obj.meta = json.loads(obj.meta)
        return EventOut.model_validate(obj)

    def get_event(self, event_id: int) -> EventOut:
        obj = self.db.query(event_repository.Event).filter(event_repository.Event.id == event_id).first()
        if not obj:
            raise Exception("Event not found")
        if obj.meta:
            obj.meta = json.loads(obj.meta)
        return EventOut.model_validate(obj)

    def list_events(self, skip: int = 0, limit: int = 100) -> list[EventOut]:
        objs = self.db.query(event_repository.Event).offset(skip).limit(limit).all()
        for obj in objs:
            if obj.meta:
                obj.meta = json.loads(obj.meta)
        return [EventOut.model_validate(o) for o in objs]

    def update_event(self, event_id: int, payload: EventUpdate) -> EventOut:
        obj = self.db.query(event_repository.Event).filter(event_repository.Event.id == event_id).first()
        if not obj:
            raise Exception("Event not found")
        update_data = payload.model_dump(exclude_unset=True)
        
        # 모든 딕셔너리 타입을 JSON으로 변환
        for key, value in update_data.items():
            if isinstance(value, dict):
                update_data[key] = json.dumps(value, cls=DateTimeEncoder)
            elif value is None:
                update_data[key] = None
                
        for k, v in update_data.items():
            setattr(obj, k, v)
        obj.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(obj)
        produce_message(key=str(obj.id), value={"event": "updated", "data": payload.model_dump()})
        
        # meta 필드를 딕셔너리로 변환
        if obj.meta:
            obj.meta = json.loads(obj.meta)
        return EventOut.model_validate(obj)

    def delete_event(self, event_id: int):
        obj = self.db.query(event_repository.Event).filter(event_repository.Event.id == event_id).first()
        if not obj:
            raise Exception("Event not found")
        self.db.delete(obj)
        self.db.commit()
        produce_message(key=str(obj.id), value={"event": "deleted"})
        return

    def publish_rotation_events(self):
        now = datetime.now()
        events = self.db.query(event_repository.Event).filter(
            event_repository.Event.type == EventType.ROTATION,
            event_repository.Event.loop == True,
            extract('hour', event_repository.Event.loop_time) == now.hour,
            extract('minute', event_repository.Event.loop_time) == now.minute
        ).all()
        for event in events:
            produce_message(key=str(event.id), value={"event": "rotation", "data": EventOut.model_validate(event).model_dump()})

    def publish_emergency_event(self, emergency_data: dict):
        produce_message(key="emergency", value={"event": "emergency", "data": emergency_data}) 