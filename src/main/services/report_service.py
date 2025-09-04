from fastapi import Depends


from infra.postgres import report as report_repository
from infra.postgres import base as database
from sqlalchemy.orm import Session

from datetime import datetime
from zoneinfo import ZoneInfo
from models.report import ChatReport
from models.chat_message import ChatMessage
from services.agents.orchestrator_agent import OrchestratorAgent

from pydub import AudioSegment
import json, re, tempfile, requests
import logging

logger = logging.getLogger(__name__)

class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

class ReportService:
    def __init__(self, db: Session = Depends(database.get_db)) -> ChatReport:
        self.db = db
        self.orchestrator = OrchestratorAgent(db)
        
    def generate_report(self, session_id: int, db: Session):
        """
        채팅 세션을 기반으로 리포트를 생성합니다.
        
        Args:
            session_id (int): 채팅 세션 ID
            db (Session): 데이터베이스 세션
            
        Returns:
            ChatReport: 생성된 리포트
        """
        logger.info(f"Generating report... : session_id = {session_id}")
        
        # 1. OrchestratorAgent를 사용하여 리포트 생성
        report_data = self.orchestrator.generate_report(session_id)
        
        # 2. 리포트 저장
        report = report_repository.Report(
            session_id=session_id,
            user_id=1,
            device_id=1,
            type="chat",
            date=int(datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y%m%d")),
            duration=report_data.duration,
            selection=json.dumps(report_data.selection, cls=DateTimeEncoder, ensure_ascii=False),
            device_data=json.dumps(report_data.device_data, cls=DateTimeEncoder, ensure_ascii=False),
            device_summary=report_data.device_summary,
            disease_summary=json.dumps(report_data.disease_summary, cls=DateTimeEncoder, ensure_ascii=False),
            summary=report_data.summary,
            created_at=datetime.now(ZoneInfo("Asia/Seoul")),
            updated_at=datetime.now(ZoneInfo("Asia/Seoul"))
        )
        
        db.add(report)
        db.commit()
        db.refresh(report)
        
        # 3. ChatReport 모델로 변환하여 반환
        return ChatReport(
            session_id=report.session_id,
            user_id=report.user_id,
            type=report.type,
            date=report.date,
            duration=report.duration,
            selection=json.loads(report.selection) if report.selection else [],
            device_data=json.loads(report.device_data) if report.device_data else {},
            device_summary=report.device_summary or "",
            disease_summary=json.loads(report.disease_summary) if report.disease_summary else {},
            summary=report.summary or "",
            created_at=report.created_at,
            updated_at=report.updated_at
        )

    def get_report(self, session_id: int, db: Session) -> ChatReport:
        """
        세션 ID로 리포트를 조회합니다.
        
        Args:
            session_id (int): 채팅 세션 ID
            
        Returns:
            ChatReport: 조회된 리포트
        """
        entity = db.query(report_repository.Report).filter(
            report_repository.Report.session_id == session_id
        ).first()
        
        if not entity:
            from fastapi import HTTPException
            raise HTTPException(status_code=404, detail="Report not found")
            
        return ChatReport(
            session_id=entity.session_id,
            user_id=entity.user_id,
            type=entity.type,
            date=entity.date,
            duration=entity.duration,
            selection=json.loads(entity.selection) if entity.selection else None,
            device_data=json.loads(entity.device_data) if entity.device_data else None,
            device_summary=entity.device_summary,
            disease_summary=json.loads(entity.disease_summary) if entity.disease_summary else None,
            summary=entity.summary,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    def list_reports(self, user_id: int = None, skip: int = 0, limit: int = 100) -> list[ChatReport]:
        """
        리포트 목록을 조회합니다.
        
        Args:
            user_id (int, optional): 사용자 ID
            skip (int, optional): 건너뛸 레코드 수
            limit (int, optional): 조회할 최대 레코드 수
            
        Returns:
            list[ChatReport]: 리포트 목록
        """
        query = self.db.query(report_repository.Report)
        if user_id:
            query = query.filter(report_repository.Report.user_id == user_id)
            
        entities = query.order_by(report_repository.Report.created_at.desc())\
            .offset(skip)\
            .limit(limit)\
            .all()
            
        return [
            ChatReport(
                session_id=e.session_id,
                user_id=e.user_id,
                type=e.type,
                date=e.date,
                duration=e.duration,
                selection=json.loads(e.selection) if e.selection else None,
                device_data=json.loads(e.device_data) if e.device_data else None,
                device_summary=e.device_summary,
                disease_summary=json.loads(e.disease_summary) if e.disease_summary else None,
                summary=e.summary,
                created_at=e.created_at,
                updated_at=e.updated_at
            ) for e in entities
        ]

    # async def generate_summary_from_voice(self, file, user_id, date, care_id, type="voice"):
    #     print ("[Report] Generating Report... : user_id = ", user_id)
    #     # Load Audio File to Memory
    #     _file = await file.read()
    #     # Generate Chat Session
    #     session_id = self.chat_service.create_chat_session(self.main_session)
    #     # Create Report Entity
    #     entity = ChatReport(session_id=session_id, user_id=user_id, care_id=care_id, date=date, type=type)
    #     # Get Device Information
    #     device_data = self.device_service.get_report_device_data(user_id, date)
    #     print("[Report] Device Information : ", device_data)
    #     entity.device = device_data
    #     entity.created_at = datetime.now()
    #     entity.updated_at = datetime.now()
    #     # Save audio file to a temporary file
    #     with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio_file:
    #         temp_audio_file.write(_file)
    #         temp_audio_file_path = temp_audio_file.name  # Get the temporary file path
    #     try:
    #         # Insert Report Metadata
    #         audio = AudioSegment.from_file(temp_audio_file_path, format="mp3")
    #         duration_seconds = len(audio) / 1000.0
    #         entity.duration = int(duration_seconds)

    #         # Convert Speech to Text
    #         chat_history = self.orchestrator.generate_chat_history(entity,voice_file_paths=[temp_audio_file_path])
    #         print("[Report] Speech To Text output Using Whisper : ", chat_history)
    #         # Insert Chat History
    #         for chat in chat_history:
    #             self.main_session.execute(query.insert_chat_query(entity.session_id, chat.idx, chat.end, chat.content, chat.type))
    #         self.main_session.commit()
    #         entity.chats = chat_history
            
    #         summary, selection = self.orchestrator.generate_report(type, entity)

    #         entity.selection = selection.output

    #         entity.summary = summary

    #         # Insert Report Entity
    #         ## convert device in date type to json
    #         self.insert_report(entity)
            
    #         if mode != "dev":
    #             self.notification_report(session_id)
    #             print("[Report] Notification Report : ", session_id)
    #         else:
    #             print("[Report] Notification Report : ", session_id)
    #     finally:
    #         # Clean up the temporary file
    #         import os
    #         if os.path.exists(temp_audio_file_path):
    #             os.remove(temp_audio_file_path)

    #     return entity
    
    # async def generate_summary_from_s3(self, file, user_id, date, consult_date, care_id, caregiver_id, type="s3"):
    #     print ("[Report] Generating Report... : user_id = ", user_id, "file = ", file)
    #     # Get S3 From Bucket
    #     temp_audio_file_path_m4a = self.s3_service.download_file(file)
    #     # Generate Chat Session
    #     session_id = self.chat_service.create_chat_session(self.main_session)
    #     # Create Report Entity
    #     entity = ChatReport(session_id=session_id, user_id=user_id, care_id=care_id, caregiver_id=caregiver_id, date=date, consult_date=consult_date, type=type)
    #     # Get Device Information
    #     device_data = self.device_service.get_report_device_data(user_id, date)
    #     print("[Report] Device Information : ", device_data)
    #     entity.device = device_data
    #     entity.created_at = datetime.now()
    #     entity.updated_at = datetime.now()
    #     try:
    #         # Insert Report Metadata
    #         audio = AudioSegment.from_file(temp_audio_file_path_m4a, format="m4a")
    #         duration_seconds = len(audio) / 1000.0
    #         entity.duration = int(duration_seconds)
            
    #         temp_audio_file_paths = self.convert_m4a_to_mp3_temp(temp_audio_file_path_m4a)

    #         chat_history = self.orchestrator.generate_chat_history(entity,voice_file_paths=temp_audio_file_paths)
    #         # Insert Chat History
    #         for chat in chat_history:
    #             self.main_session.execute(query.insert_chat_query(entity.session_id, chat.idx, chat.end, chat.content, chat.type))
    #         self.main_session.commit()
    #         entity.chats = chat_history
            
    #         summary, selection = self.orchestrator.generate_report(type, entity)

    #         entity.selection = selection.output

    #         entity.summary = summary

    #         # Insert Report Entity
    #         ## convert device in date type to json
    #         self.insert_report(entity)
            
    #         if mode != "dev":
    #             self.notification_report(session_id)
    #             print("[Report] Notification Report : ", session_id)
    #         else:
    #             print("[Report] Notification Report : ", session_id)
    #     finally:
    #         # Clean up the temporary file
    #         import os
    #         if os.path.exists(temp_audio_file_path_m4a):
    #             os.remove(temp_audio_file_path_m4a)
    #         for temp_audio_file_path in temp_audio_file_paths:
    #             if os.path.exists(temp_audio_file_path):
    #                 os.remove(temp_audio_file_path)

    # def convert_m4a_to_mp3_temp(self, input_file: str) -> list[str]:
    #     """
    #     Converts an m4a file to mp3 format and saves it as a temporary file.
    #     10 minutes of audio is split into chunks and saved as separate mp3 files.

    #     Args:
    #         input_file (str): Path to the input m4a file.

    #     Returns:
    #         str: Paths to the temporary mp3 file if successful.
    #     """
    #     try:
    #         # Load m4a file
    #         audio = AudioSegment.from_file(input_file, format="m4a")
    #         total_duration = len(audio) / 1000  # Total duration in seconds
    #         chunks = []
    #         paths = []
    #         # Split the audio into chunks of 10 minutes each
    #         for i in range(0, int(total_duration), 600):
    #             start = i * 1000  # Start time in milliseconds
    #             end = min((i + total_duration) * 1000, len(audio))
    #             chunk = audio[start:end]
    #             chunks.append(chunk)
                
    #         # Create a temporary file for the mp3 output
    #         for chunk in chunks:
    #             with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
    #                 temp_file_path = temp_file.name 

    #             # Export the audio as an mp3 to the temporary file
    #             chunk.export(temp_file_path, format="mp3")
    #             paths.append(temp_file_path)
    #             print(f"Conversion successful. Temporary file saved at: {temp_file_path}")
            
    #         return paths
    #     except Exception as e:
    #         print(f"An error occurred: {e}")
    #         raise
    
    # def insert_report(self, entity: ChatReport):
    #     self.main_session.execute(query.insert_chat_report_query(
    #         entity.session_id, entity.user_id, entity.care_id, entity.caregiver_id, entity.type, entity.date, entity.consult_date, entity.duration,
    #         json.dumps(entity.selection), json.dumps([device.model_dump() for device in entity.device]), entity.summary))
    #     self.main_session.commit()
    #     return entity

    # def notification_report(self, session_id):
    #     # Send Report Care Port
    #     # URL 및 데이터 설정
    #     url = "https://mate.livon.care/ai/report/callback"
    #     data = {"sessionId": session_id}

    #     try:
    #         # POST 요청 보내기
    #         response = requests.post(url, json=data)

    #         # 응답 확인
    #         if response.status_code == 200:
    #             print("Report Notification Success:", response.json())  # JSON 응답 출력
    #         else:
    #             print(f"Report Notification Fail: {response.status_code}, {response.text}")

    #     except requests.exceptions.RequestException as e:
    #         print("Report Notification Error:", e)


