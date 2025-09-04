from fastapi import APIRouter, Depends, Body, Request
from sqlalchemy.orm import Session
from infra.postgres import base as database
from services.login_service import LoginService
from models.user import UserToken
from config import KAKAO_CLIENT_ID, KAKAO_REDIRECT_URI
import os

login_router = APIRouter(prefix="/api/login", tags=["login"])


@login_router.post("/kakao-code", response_model=UserToken)
def kakao_login(auth_code: str = Body(...), db: Session = Depends(database.get_db)):
    service = LoginService(db)
    return service.kakao_login_by_code(auth_code, KAKAO_CLIENT_ID, KAKAO_REDIRECT_URI)

@login_router.post("/kakao-token", response_model=UserToken)
def kakao_login_token(access_token: str = Body(...), db: Session = Depends(database.get_db)):
    service = LoginService(db)
    return service.kakao_login_by_token(access_token)

@login_router.post("/refresh-token", response_model=UserToken)
def refresh_token(user_id: int = Body(...), refresh_token: str = Body(...), db: Session = Depends(database.get_db)):
    service = LoginService(db)
    return service.refresh_token(user_id, refresh_token)

@login_router.post("/session")
def create_session(
    user_id: int = Body(...),
    access_token: str = Body(...),
    request: Request = None,
    db: Session = Depends(database.get_db)
):
    user_agent = request.headers.get("user-agent", "") if request else ""
    ip_address = request.client.host if request and request.client else ""
    service = LoginService(db)
    session_id = service.create_session(user_id, access_token, user_agent, ip_address)
    return {"session_id": session_id}

@login_router.post("/logout")
def logout(access_token: str = Body(...), db: Session = Depends(database.get_db)):
    service = LoginService(db)
    service.logout_session(access_token)
    return {"result": "ok"}

@login_router.get("/sessions/{user_id}")
def get_sessions(user_id: int, db: Session = Depends(database.get_db)):
    service = LoginService(db)
    sessions = service.get_active_sessions(user_id)
    return [
        {
            "session_id": s.id,
            "user_agent": s.user_agent,
            "ip_address": s.ip_address,
            "created_at": s.created_at,
            "expired_at": s.expired_at
        } for s in sessions
    ] 