from fastapi import APIRouter, Form, UploadFile, Depends, BackgroundTasks, File, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from models.report import ChatReport
from services.report_service import ReportService
from infra.postgres import base as database

# from services.report_service import ReportService
# from models.chat import Chat

report_router = APIRouter(prefix="/api/report", tags=["report"])
# report_service = ReportService()

# @report_router.get("", tags=["chat"])
# def create_chat_session(db: Session = Depends(database.get_db)) -> Chat:
#     return chat_service.create_chat_session(db)

@report_router.post("", tags=["report"])
async def generate_report_by_voice( file: UploadFile, 
                                    user_id: int = Form(...), 
                                    date: int = Form(...),
                                    care_id: str = Form(None)
                                    ):
    # eneity = await report_service.generate_summary_from_voice(file, user_id, date, care_id)
    return { "success": "true", "message": "요청에 성공하였습니다." , "entity": "eneity"}

@report_router.post("/s3", tags=["report"])
async def generate_report_by_s3(background_tasks: BackgroundTasks,
                                file: str = Form(...), 
                                user_id: int = Form(...), 
                                caregiver_id: int = Form(...),
                                date: int = Form(...),
                                consult_date : str = Form(...),
                                care_id: str = Form(None)
                                ):
    '''
    Generate report by s3 file
    file: s3 file path -> voice file(.m4a) 
    user_id: user id -> patient id
    care_id: care id -> caregiver id
    date: date -> date of the voice file
    '''
    # background_tasks.add_task(report_service.generate_summary_from_s3, file, user_id, date, consult_date, care_id, caregiver_id)
    return { "success": "true", "message": "요청에 성공하였습니다." }

@report_router.get("/{session_id}", response_model=ChatReport)
def get_report(session_id: int, db: Session = Depends(database.get_db)) -> ChatReport:

    return ReportService(db).get_report(session_id)

@report_router.get("", response_model=List[ChatReport])
def list_reports(user_id: Optional[int] = None, skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)) -> List[ChatReport]:
    return ReportService(db).list_reports(user_id, skip, limit)

@report_router.post("/sessions/{session_id}", response_model=ChatReport)
def generate_report(
    session_id: int,
    db: Session = Depends(database.get_db)
) -> ChatReport:
    report_service = ReportService(db)
    try:
        report = report_service.generate_report(session_id, db)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@report_router.get("/sessions/{session_id}", response_model=ChatReport)
def get_report(
    session_id: int,
    db: Session = Depends(database.get_db)
) -> ChatReport:
    report_service = ReportService(db)
    try:
        report = report_service.get_report(session_id, db)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

