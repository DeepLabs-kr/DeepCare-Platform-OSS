from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from infra.postgres import base as database
from services.user_service import UserService
from models.user import User
from typing import List

user_router = APIRouter(prefix="/api/user", tags=["user"])

@user_router.post("", response_model=User)
def create_user(payload: dict = Body(...), db: Session = Depends(database.get_db)) -> User:
    service = UserService(db)
    return service.create_user(payload)

@user_router.get("/{user_id}", response_model=User)
def get_user(user_id: int, db: Session = Depends(database.get_db)) -> User:
    service = UserService(db)
    return service.get_user(user_id)

@user_router.put("/{user_id}", response_model=User)
def update_user(user_id: int, payload: dict = Body(...), db: Session = Depends(database.get_db)) -> User:
    service = UserService(db)
    return service.update_user(user_id, payload)

@user_router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(database.get_db)):
    service = UserService(db)
    service.delete_user(user_id)

@user_router.post("/caregiver/{caregiver_id}/elder/{elder_id}")
def add_caregiver_to_elder(caregiver_id: int, elder_id: int, db: Session = Depends(database.get_db)):
    service = UserService(db)
    service.add_caregiver_to_elder(caregiver_id, elder_id)

@user_router.post("/guardian/{guardian_id}/elder/{elder_id}")
def add_guardian_to_elder(guardian_id: int, elder_id: int, db: Session = Depends(database.get_db)):
    service = UserService(db)
    service.add_guardian_to_elder(guardian_id, elder_id)

@user_router.delete("/caregiver/{caregiver_id}/elder/{elder_id}")
def remove_caregiver_from_elder(caregiver_id: int, elder_id: int, db: Session = Depends(database.get_db)):
    service = UserService(db)
    service.remove_caregiver_from_elder(caregiver_id, elder_id)

@user_router.delete("/guardian/{guardian_id}/elder/{elder_id}")
def remove_guardian_from_elder(guardian_id: int, elder_id: int, db: Session = Depends(database.get_db)):
    service = UserService(db)
    service.remove_guardian_from_elder(guardian_id, elder_id) 