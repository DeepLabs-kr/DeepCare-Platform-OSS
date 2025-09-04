from openai import OpenAI

from services.agents.speech_to_text_agent import SpeechToTextAgent
from services.agents.speaker_mapping_agent import SpeakerMappingAgent
from services.agents.report_summary_agent import SummaryAgent
from services.agents.report_selection_agent import SelectionAgent
from services.agents.report_device_agent import DeviceAgent
from services.agents.report_disease_agent import DiseaseAgent
from services.sensor_service import SensorService

from models.report import ChatReport
from infra.postgres import chat_message as chat_message_repository
from infra.postgres import base as database

from sqlalchemy.orm import Session
import asyncio, logging, json
from datetime import datetime

class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

class OrchestratorAgent:
    def __init__(self, db: Session):
        self.db = db
        self.sensor_service = SensorService(db)
        self.speech_to_text_agent = SpeechToTextAgent()
        self.speaker_mapping_agent = SpeakerMappingAgent()
        self.selection_agent = SelectionAgent()
        self.summary_agent = SummaryAgent()
        self.device_agent = DeviceAgent()
        self.disease_agent = DiseaseAgent()

    def generate_report(self, session_id: int) -> ChatReport:
        # TODO : Asyncio로 구현
        # 1. 채팅 내역 조회
        chat_query = self.db.query(chat_message_repository.ChatMessageModel)
        chat_history = chat_query.filter(chat_message_repository.ChatMessageModel.session_id == session_id).all()
        
        # 채팅 내역을 리스트로 변환
        chat_history_list = [
            {
                "id": chat.id,
                "session_id": chat.session_id,
                "user_id": 1,  # 기본 사용자 ID 설정
                "role": chat.role,
                "content": chat.content,
                "emotion": chat.emotion,
                "created_at": chat.created_at,
                "updated_at": chat.updated_at
            }
            for chat in chat_history
        ]

        # 2. 채팅 내역 요약
        chat_summary_output = self.summary_agent.process(input=str(chat_history_list), vaild_json=False)
        summary = chat_summary_output.output
        
        # 3. 수치 데이터 선택
        selection_output = self.selection_agent.process(input=str(chat_history_list))
        selection = selection_output.output
        
        # 4. 디바이스 데이터 조회
        device_data = self.sensor_service.list_sensors(dependency_id=1)
        logging.info(f"Session {session_id} : Device Data: {device_data}")
        # TODO : 오늘, 주간, 월간 데이터 통계 생성

        # 5. 디바이스 데이터 요약
        device_summary_output = self.device_agent.process(input=str(device_data), vaild_json=False)
        device_summary = device_summary_output.output
        
        # 6. 대화 내용 기반 질병 분석
        disease_summary_output = self.disease_agent.process(input=str(chat_history_list))
        disease_summary = disease_summary_output.output

        #7. 대화 시간 계산
        duration = int(self.calculate_duration(chat_history))
        
        # 디바이스 데이터를 딕셔너리로 변환
        device_data_dict = {
            "sensors": [sensor.dict() for sensor in device_data] if device_data else []
        }
        
        return ChatReport(
            session_id=session_id,
            duration=duration,
            chats=chat_history_list,
            summary=summary,
            selection=selection,
            device_data=device_data_dict,
            device_summary=device_summary,
            disease_summary=disease_summary
        )

    def generate_chat_history(self, entity: ChatReport, voice_file_paths = None):
        if voice_file_paths is None:
            print("Voice file path is missing")
            return None
        speech_to_text_output = ""
        for voice_file_path in voice_file_paths:
            speech_to_text_output = speech_to_text_output + self.speech_to_text_agent.process(input_file=voice_file_path)
        speaker_mapping_output = self.speaker_mapping_agent.process(input=speech_to_text_output)
        chat_history = self.speaker_mapping_agent.mapping_entity(speaker_mapping_output.output, entity.session_id)
        return chat_history
    
    def calculate_duration(self, chat_history):
        # 대화 내역에서 대화 시작 시간과 끝 시간을 추출
        start_time = chat_history[0].created_at
        end_time = chat_history[-1].created_at

        if start_time is None or end_time is None:
            return 0

        return (end_time - start_time).total_seconds()
