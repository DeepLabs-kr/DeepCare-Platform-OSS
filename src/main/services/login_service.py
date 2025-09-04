from datetime import datetime, timedelta, UTC
from sqlalchemy.orm import Session
from infra.postgres import user as user_repository
from infra.postgres import session as session_repository
from models.user import User, UserToken
from fastapi import HTTPException, Request
import secrets, requests
import logging

class LoginService:
    def __init__(self, db: Session):
        self.db = db

    def kakao_login_by_code(self, auth_code: str, client_id: str, redirect_uri: str) -> UserToken:
        token_url = "https://kauth.kakao.com/oauth/token"
        token_data = {
            "grant_type": "authorization_code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "code": auth_code
        }
        token_headers = {"Content-Type": "application/x-www-form-urlencoded"}
        token_res = requests.post(token_url, data=token_data, headers=token_headers)
        if not token_res.ok:
            raise HTTPException(status_code=400, detail="카카오 토큰 요청 실패")
        access_token = token_res.json().get("access_token")
        return self.kakao_login_by_token(access_token)

    def kakao_login_by_token(self, access_token: str) -> UserToken:
        user_info_url = "https://kapi.kakao.com/v2/user/me"
        user_info_headers = {"Authorization": f"Bearer {access_token}"}
        user_info_res = requests.get(user_info_url, headers=user_info_headers)
        if not user_info_res.ok:
            raise HTTPException(status_code=400, detail="카카오 사용자 정보 요청 실패")
        kakao_user = user_info_res.json()
        kakao_id = str(kakao_user["id"])
        kakao_email = kakao_user["kakao_account"].get("email")
        kakao_name = kakao_user["kakao_account"].get("profile", {}).get("nickname", "")

        user = self.db.query(user_repository.User).filter_by(provider="kakao", provider_id=kakao_id).first()
        if not user:
            user_data = {
                "name": kakao_name,
                "email": kakao_email,
                "provider": "kakao",
                "provider_id": kakao_id,
                "created_at": datetime.now(UTC),
                "updated_at": datetime.now(UTC)
            }
            user = user_repository.User(**user_data)
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
        return self.issue_token(user.id)

    def issue_token(self, user_id: int) -> UserToken:
        access_token = secrets.token_urlsafe(32)
        refresh_token = secrets.token_urlsafe(32)
        expired_at = datetime.now(UTC) + timedelta(days=30)
        token = self.db.query(user_repository.UserToken).filter_by(user_id=user_id).first()
        if not token:
            token = user_repository.UserToken(
                user_id=user_id,
                access_token=access_token,
                refresh_token=refresh_token,
                expired_at=expired_at
            )
            self.db.add(token)
        else:
            token.access_token = access_token
            token.refresh_token = refresh_token
            token.expired_at = expired_at
        self.db.commit()
        self.db.refresh(token)
        return UserToken.model_validate(token)

    def refresh_token(self, user_id: int, refresh_token: str) -> UserToken:
        token = self.db.query(user_repository.UserToken).filter(
            user_repository.UserToken.user_id == user_id,
            user_repository.UserToken.refresh_token == refresh_token
        ).first()
        if not token:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        if token.expired_at < datetime.now(UTC):
            raise HTTPException(status_code=401, detail="Refresh token expired")
        new_access_token = secrets.token_urlsafe(32)
        new_refresh_token = secrets.token_urlsafe(32)
        new_expired_at = datetime.now(UTC) + timedelta(days=30)
        token.access_token = new_access_token
        token.refresh_token = new_refresh_token
        token.expired_at = new_expired_at
        self.db.commit()
        self.db.refresh(token)
        return UserToken.model_validate(token)

    def create_session(self, user_id: int, access_token: str, user_agent: str, ip_address: str) -> int:
        expired_at = datetime.now(UTC) + timedelta(days=30)
        session = session_repository.UserSession(
            user_id=user_id,
            access_token=access_token,
            user_agent=user_agent,
            ip_address=ip_address,
            created_at=datetime.now(UTC),
            expired_at=expired_at,
            is_active=1
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session.id

    def logout_session(self, access_token: str):
        session = self.db.query(session_repository.UserSession).filter_by(access_token=access_token, is_active=1).first()
        if session:
            session.is_active = 0
            self.db.commit()

    def get_active_sessions(self, user_id: int):
        return self.db.query(session_repository.UserSession).filter_by(user_id=user_id, is_active=1).all() 