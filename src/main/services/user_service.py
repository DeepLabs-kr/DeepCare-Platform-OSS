from datetime import datetime, timedelta, UTC
from sqlalchemy.orm import Session
from infra.postgres import user as user_repository
from models.user import User, UserToken, Caregiver, Guardian, Elder
from fastapi import HTTPException, status
import secrets

class UserService:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, user_data: dict) -> User:
        # FCM 토큰 발급 (실제 환경에서는 클라이언트에서 받아오거나, 서버에서 생성/연동)
        fcm_token = user_data.get('fcm_token')
        if not fcm_token:
            # 예시: 임의의 토큰 생성 (실제 서비스에서는 클라이언트에서 받아오는 것이 일반적)
            fcm_token = secrets.token_urlsafe(64)
        user = user_repository.User(**user_data, fcm_token=fcm_token, created_at=datetime.now(UTC), updated_at=datetime.now(UTC))
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return User.model_validate(user)

    def get_user(self, user_id: int) -> User:
        user = self.db.query(user_repository.User).filter(user_repository.User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return User.model_validate(user)

    def update_user(self, user_id: int, update_data: dict) -> User:
        user = self.db.query(user_repository.User).filter(user_repository.User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        for key, value in update_data.items():
            setattr(user, key, value)
        user.updated_at = datetime.now(UTC)
        self.db.commit()
        self.db.refresh(user)
        return User.model_validate(user)

    def delete_user(self, user_id: int):
        user = self.db.query(user_repository.User).filter(user_repository.User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        self.db.delete(user)
        self.db.commit()

    def issue_token(self, user_id: int) -> UserToken:
        access_token = secrets.token_urlsafe(32)
        refresh_token = secrets.token_urlsafe(32)
        expired_at = datetime.now(UTC) + timedelta(days=30)
        token = user_repository.UserToken(
            user_id=user_id,
            access_token=access_token,
            refresh_token=refresh_token,
            expired_at=expired_at
        )
        self.db.add(token)
        self.db.commit()
        return UserToken.model_validate(token)

    def get_token(self, user_id: int) -> UserToken:
        token = self.db.query(user_repository.UserToken).filter(user_repository.UserToken.user_id == user_id).first()
        if not token:
            raise HTTPException(status_code=404, detail="Token not found")
        return UserToken.model_validate(token)

    def set_role_by_code(self, user_id: int, code: str) -> User:
        # code에 따라 role 부여 (예: "CG"=caregiver, "GD"=guardian, "ED"=elder)
        user = self.db.query(user_repository.User).filter(user_repository.User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        code_map = {"CG": "caregiver", "GD": "guardian", "ED": "elder"}
        if code not in code_map:
            raise HTTPException(status_code=400, detail="Invalid code")
        user.role = code_map[code]
        self.db.commit()
        self.db.refresh(user)
        return User.model_validate(user)

    def add_caregiver_to_elder(self, caregiver_id: int, elder_id: int):
        caregiver = self.db.query(user_repository.User).filter(user_repository.User.id == caregiver_id).first()
        elder = self.db.query(user_repository.User).filter(user_repository.User.id == elder_id).first()
        if not caregiver or not elder:
            raise HTTPException(status_code=404, detail="User not found")
        caregiver.caregiving_elders.append(elder)
        self.db.commit()

    def add_guardian_to_elder(self, guardian_id: int, elder_id: int):
        guardian = self.db.query(user_repository.User).filter(user_repository.User.id == guardian_id).first()
        elder = self.db.query(user_repository.User).filter(user_repository.User.id == elder_id).first()
        if not guardian or not elder:
            raise HTTPException(status_code=404, detail="User not found")
        guardian.guarding_elders.append(elder)
        self.db.commit()

    def remove_caregiver_from_elder(self, caregiver_id: int, elder_id: int):
        caregiver = self.db.query(user_repository.User).filter(user_repository.User.id == caregiver_id).first()
        elder = self.db.query(user_repository.User).filter(user_repository.User.id == elder_id).first()
        if not caregiver or not elder:
            raise HTTPException(status_code=404, detail="User not found")
        caregiver.caregiving_elders.remove(elder)
        self.db.commit()

    def remove_guardian_from_elder(self, guardian_id: int, elder_id: int):
        guardian = self.db.query(user_repository.User).filter(user_repository.User.id == guardian_id).first()
        elder = self.db.query(user_repository.User).filter(user_repository.User.id == elder_id).first()
        if not guardian or not elder:
            raise HTTPException(status_code=404, detail="User not found")
        guardian.guarding_elders.remove(elder)
        self.db.commit()

    def refresh_token(self, user_id: int, refresh_token: str) -> UserToken:
        token = self.db.query(user_repository.UserToken).filter(
            user_repository.UserToken.user_id == user_id,
            user_repository.UserToken.refresh_token == refresh_token
        ).first()
        if not token:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        if token.expired_at < datetime.now(UTC):
            raise HTTPException(status_code=401, detail="Refresh token expired")

        # 새 토큰 발급
        new_access_token = secrets.token_urlsafe(32)
        new_refresh_token = secrets.token_urlsafe(32)
        new_expired_at = datetime.now(UTC) + timedelta(days=30)

        token.access_token = new_access_token
        token.refresh_token = new_refresh_token
        token.expired_at = new_expired_at
        self.db.commit()
        self.db.refresh(token)
        return UserToken.model_validate(token)

    def update_fcm_token(self, user_id: int, fcm_token: str) -> User:
        user = self.db.query(user_repository.User).filter(user_repository.User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        user.fcm_token = fcm_token
        user.updated_at = datetime.now(UTC)
        self.db.commit()
        self.db.refresh(user)
        return User.model_validate(user) 