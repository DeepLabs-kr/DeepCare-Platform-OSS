# Database
from infra.postgres import chat_message as chat_message_repository
from infra.postgres import chat_session as chat_session_repository
from infra.postgres import report as chat_report_repository
from infra.postgres import base as database
from sqlalchemy.orm import Session
# Models
from models.chat_session import ChatSession, ChatSessionBase, ChatSessionCreate, ChatSessionUpdate
from models.chat_message import ChatMessage, ChatMessageBase, ChatMessageCreate, MessageRole

# Services
from services.agents.chat_agent import ChatAgent
from services.agents.chat_session_agent import ChatSessionAgent
from services.report_service import ReportService
from services.sensor_service import SensorService
from datetime import datetime
from zoneinfo import ZoneInfo
import json, threading, re
from typing import List, Optional
from sqlalchemy import desc

from fastapi import Depends

class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

class ChatService:
    def __init__(self, db: Session = Depends(database.get_db)):
        self.db = db
        self.chat_agent = ChatAgent()
        self.chat_session_agent = ChatSessionAgent()
        self.sensor_service = SensorService(db)
        self.report_service = ReportService(db)

    def create_chat_session(self, session_data: ChatSessionCreate) -> ChatMessage:
        chat_session_query = self.db.query(chat_session_repository.ChatSessionModel)
        entity = chat_session_query.order_by(chat_session_repository.ChatSessionModel.id.desc()).first()
        id = 0
        if entity is not None:
            id = entity.id + 1
        entity = chat_session_repository.ChatSessionModel(
            id=id,
            user_id=session_data.user_id,
            event_id=session_data.event_id,
            created_at=datetime.now(ZoneInfo("Asia/Seoul")),
            updated_at=datetime.now(ZoneInfo("Asia/Seoul"))
        )
        self.db.add(entity)
        self.db.commit()
        return entity

    def create_chat_session_with_user_message(self, session_data: ChatSessionCreate) -> ChatMessage:
        chat_session_query = self.db.query(chat_session_repository.ChatSessionModel)
        entity = chat_session_query.order_by(chat_session_repository.ChatSessionModel.id.desc()).first()
        id = 0
        if entity is not None:
            id = entity.id + 1
        entity = chat_session_repository.ChatSessionModel(
            id=id,
            user_id=session_data.user_id,
            event_id=session_data.event_id,
            created_at=datetime.now(ZoneInfo("Asia/Seoul")),
            updated_at=datetime.now(ZoneInfo("Asia/Seoul"))
        )
        self.db.add(entity)
        self.db.commit()
        return self.continue_chat(ChatMessageCreate(
            session_id=id,
            user_id=session_data.user_id,
            idx=0,
            role=MessageRole.USER,
            end=False,
            content="start"
        ))
    
    def continue_chat(self, user_message: ChatMessageCreate) -> ChatMessage:
        # 1. 기존 대화 이력 조회
        chat_query = self.db.query(chat_message_repository.ChatMessageModel)
        chat_history = chat_query.filter(chat_message_repository.ChatMessageModel.session_id == user_message.session_id).order_by(chat_message_repository.ChatMessageModel.idx.desc()).all()
        chat_history_list = [{"idx" : chat.idx, "role": chat.role, "content": chat.content, "emotion": chat.emotion} for chat in chat_history]

        # 2. 사용자 대화 적재
        _user_message = chat_message_repository.ChatMessageModel(
            session_id=user_message.session_id,
            idx=len(chat_history_list),
            role=MessageRole.USER,
            emotion=user_message.emotion,
            end=False,
            content=user_message.content,
            created_at=datetime.now(ZoneInfo("Asia/Seoul")),
            updated_at=datetime.now(ZoneInfo("Asia/Seoul"))
        )
        self.db.add(_user_message)
        self.db.commit()
        self.db.refresh(_user_message)
        
        # 2-1. 사용자 대화 리스트 추가
        chat_history_list.append({
            "idx" : _user_message.idx,
            "role": _user_message.role,
            "content": _user_message.content,
            "emotion": _user_message.emotion
        })
        # 2. 디바이스 데이터 조회
        # TODO: 디바이스 데이터 조회 방식 변경 (Session ID 기반으로 Device ID 조회하여 데이터 조회)
        device_data = self.sensor_service.list_sensors(1)
        device_data_dict = [sensor.model_dump() for sensor in device_data]
        
        # 3. 챗봇 응답 생성 (대화 이력 반영)
        prompt = f"\n[사용자 입력]: {user_message.content}" + "[대화 이력]" + str(chat_history_list) + f"\n[디바이스 데이터] \n" + json.dumps(device_data_dict, cls=DateTimeEncoder, ensure_ascii=False)
        response = self.chat_agent.process(input=prompt)
        print(prompt)
        # 3. 챗봇 응답 DB 저장
        new_chat = chat_message_repository.ChatMessageModel(
            session_id=user_message.session_id,
            idx=len(chat_history_list),
            role="assistant",
            end=response.output["end"],
            emotion=response.output["emotion"],
            content=response.output["content"],
            created_at=datetime.now(ZoneInfo("Asia/Seoul")),
            updated_at=datetime.now(ZoneInfo("Asia/Seoul"))
        )
        self.db.add(new_chat)
        self.db.commit()
        self.db.refresh(new_chat)

        chat_history_list.append({
            "idx" : new_chat.idx,
            "role": new_chat.role,
            "content": new_chat.content,
            "emotion": new_chat.emotion
        })
        
        # 4. end==true면 백그라운드에서 리포트, 대화 세션 요약 생성
        if response.output["end"]:
            # 4.1 리포트 생성
            report_thread = threading.Thread(target=self.report_service.generate_report, args=(user_message.session_id, self.db), daemon=True)
            report_thread.start()
            # 4.2 대화 세션 요약
            session_thread = threading.Thread(target=self.create_chat_session_summary, args=(user_message.session_id, chat_history_list), daemon=True)
            session_thread.start()

        # 5. 마지막 챗봇 응답 반환
        return ChatMessage(
            id=new_chat.id,
            session_id=user_message.session_id,
            user_id=user_message.user_id,
            idx=len(chat_history_list),
            role="assistant",
            content=new_chat.content,
            emotion=new_chat.emotion,
            end=new_chat.end,
            created_at=new_chat.created_at,
            updated_at=new_chat.updated_at
        )

    def create_chat_session_summary(self, session_id, chat_history_list):
        response = self.chat_session_agent.process(input=chat_history_list)
        self.db.query(chat_session_repository.ChatSessionModel).filter(chat_session_repository.ChatSessionModel.id == session_id).update({
            chat_session_repository.ChatSessionModel.title: response.output.get("title", ""),
            chat_session_repository.ChatSessionModel.context: response.output.get("context", ""), 
            chat_session_repository.ChatSessionModel.keywords: response.output.get("keywords", ""),
            chat_session_repository.ChatSessionModel.updated_at: datetime.now(ZoneInfo("Asia/Seoul"))
        })
        self.db.commit()
        
    # TODO: 조회 조건 추가 (필터링, 페이징 등)
    def get_all_chat_sessions(self):
        data = self.db.query(chat_session_repository.ChatSessionModel).filter(chat_session_repository.ChatSessionModel.context != None).order_by(chat_session_repository.ChatSessionModel.id.desc()).all()
        result = []
        for entity in data:
            chats = self.db.query(chat_message_repository.ChatMessageModel).filter(chat_message_repository.ChatMessageModel.session_id == entity.id).all()
            chat_messages = [
                ChatMessage(
                    session_id=chat.session_id,
                    id=chat.id,
                    idx=chat.idx,
                    role=chat.role,
                    end=chat.end,
                    content=chat.content,
                    emotion=chat.emotion,
                    user_id=entity.user_id,
                    created_at=chat.created_at,
                    updated_at=chat.updated_at
                ) for chat in chats
            ]
            result.append(ChatSession(
                id=entity.id,
                user_id=entity.user_id,
                event_id=entity.event_id,
                title=entity.title,
                context=entity.context,
                keywords=entity.keywords.split(",") if entity.keywords else [],
                created_at=entity.created_at,
                updated_at=entity.updated_at,
                chats=chat_messages
            ))
        return result

    def get_chats_by_id(self, session_id: int):
        entity = self.db.query(chat_session_repository.ChatSessionModel).filter(chat_session_repository.ChatSessionModel.id == session_id).first()
        chats = self.db.query(chat_message_repository.ChatMessageModel).filter(chat_message_repository.ChatMessageModel.session_id == session_id).all()
        return ChatSession (
            id=entity.id,
            user_id=entity.user_id,
            event_id=entity.event_id,
            title=entity.title,
            context=entity.context,
            keywords=entity.keywords.split(",") if entity.keywords else [],
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            chats=[ChatMessage(session_id=chat.session_id,
                               id=chat.id,
                        idx=chat.idx,
                        role=chat.role,
                        end=chat.end,
                        content=chat.content,
                        emotion=chat.emotion,
                        user_id=entity.user_id,
                        created_at=chat.created_at,
                        updated_at=chat.updated_at
                        ) for chat in chats],
        )
    
    def get_latest_chat_session(self):
        entity = self.db.query(chat_session_repository.ChatSessionModel).filter(chat_session_repository.ChatSessionModel.context != None).order_by(chat_session_repository.ChatSessionModel.id.desc()).first()
        if not entity:
            return None
        chats = self.db.query(chat_message_repository.ChatMessageModel).filter(chat_message_repository.ChatMessageModel.session_id == entity.id).all() 
        return ChatSession(
            id=entity.id,
            user_id=entity.user_id,
            event_id=entity.event_id,
            title=entity.title,
            context=entity.context,
            keywords=entity.keywords.split(",") if entity.keywords else [],
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            chats=[ChatMessage(
                session_id=chat.session_id,
                id=chat.id,
                idx=chat.idx,
                role=chat.role,
                end=chat.end,
                content=chat.content,
                emotion=chat.emotion,
                user_id=entity.user_id,
                created_at=chat.created_at,
                updated_at=chat.updated_at
            ) for chat in chats]
        )
    

    
    def get_report_by_id(self, session_id: int, db: Session):
        entity = db.query(chat_report_repository.ChatReport).filter(chat_report_repository.ChatReport.session_id == session_id).first()
        print(entity.content)
        data = json.loads(entity.content)
        fomatted_data = json.dumps(data, ensure_ascii=False)
        converted_data = json.loads(fomatted_data)
        converted_data['created_at'] = entity.created_at.strftime('%Y-%m-%d %H:%M')
        converted_data['session_id'] = session_id
        return converted_data
    
    # def insert_chat_history(self, chat_history, session_id, db: Session):
        
    #     for chat in chat_history:
    #         self.main_session.execute(query.insert_chat_query(session_id, chat.idx, chat.end, chat.content, chat.type))
    #     self.main_session.commit()

    def get_session(self, session_id: int) -> Optional[ChatSessionBase]:
        return self.db.query(chat_session_repository.ChatSessionModel).filter(chat_session_repository.ChatSessionModel.id == session_id).first()

    def get_user_sessions(self, user_id: str) -> List[ChatSessionBase]:
        return self.db.query(chat_session_repository.ChatSessionModel)\
            .filter(chat_session_repository.ChatSessionModel.user_id == user_id)\
            .order_by(desc(chat_session_repository.ChatSessionModel.updated_at))\
            .all()

    def update_session(self, session_id: int, session_data: ChatSessionUpdate) -> Optional[ChatSessionBase]:
        db_session = self.get_session(session_id)
        if not db_session:
            return None

        update_data = session_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_session, key, value)

        self.db.commit()
        self.db.refresh(db_session)
        return db_session

    def delete_session(self, session_id: int) -> bool:
        db_session = self.get_session(session_id)
        if not db_session:
            return False

        self.db.delete(db_session)
        self.db.commit()
        return True

    def generate_session_summary(self, session_id: int) -> ChatSession:
        # 1. 채팅 세션과 메시지 조회
        entity = self.db.query(chat_session_repository.ChatSessionModel).filter(chat_session_repository.ChatSessionModel.id == session_id).first()
        chats = self.db.query(chat_message_repository.ChatMessageModel).filter(chat_message_repository.ChatMessageModel.session_id == session_id).all()
        
        # 2. 채팅 이력 리스트 생성
        chat_history_list = [{"idx": chat.idx, "role": chat.role, "content": chat.content, "emotion": chat.emotion} for chat in chats]
        
        # 3. ChatSessionAgent를 사용하여 요약 생성
        response = self.chat_session_agent.process(input=chat_history_list)
        
        # 4. 요약 정보 업데이트
        self.db.query(chat_session_repository.ChatSessionModel).filter(chat_session_repository.ChatSessionModel.id == session_id).update({
            chat_session_repository.ChatSessionModel.title: response.output.get("title", ""),
            chat_session_repository.ChatSessionModel.context: response.output.get("context", ""),
            chat_session_repository.ChatSessionModel.keywords: response.output.get("keywords", ""),
            chat_session_repository.ChatSessionModel.updated_at: datetime.now(ZoneInfo("Asia/Seoul"))
        })
        self.db.commit()
        
        # 5. 업데이트된 세션 정보 반환
        return ChatSession(
            id=entity.id,
            user_id=entity.user_id,
            event_id=entity.event_id,
            title=response.output.get("title", ""),
            context=response.output.get("context", ""),
            keywords=response.output.get("keywords", "").split(","),
            created_at=entity.created_at,
            updated_at=datetime.now(ZoneInfo("Asia/Seoul")),
            chats=[ChatMessage(
                session_id=chat.session_id,
                id=chat.id,
                idx=chat.idx,
                role=chat.role,
                end=chat.end,
                content=chat.content,
                emotion=chat.emotion,
                user_id=entity.user_id,
                created_at=chat.created_at,
                updated_at=chat.updated_at
            ) for chat in chats]
        )

