from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from models.chat_session import ChatSession, ChatSessionCreate, ChatSessionUpdate
from models.chat_message import ChatMessage, ChatMessageCreate, MessageRole
from services.chat_service import ChatService
from infra.postgres import base as database

chat_router = APIRouter(prefix="/api/chat", tags=["chat"])

@chat_router.post("/sessions", response_model=ChatMessage)
def create_chat_session(
    session_data: ChatSessionCreate,
    db: Session = Depends(database.get_db)
) -> ChatMessage:
    chat_service = ChatService(db)
    return chat_service.create_chat_session_with_user_message(session_data)

@chat_router.get("/sessions", response_model=List[ChatSession])
def get_all_chat_sessions(
    is_latest: bool = False,
    db: Session = Depends(database.get_db)
) -> List[ChatSession]:
    chat_service = ChatService(db)
    if is_latest:
        return [chat_service.get_latest_chat_session()]
    return chat_service.get_all_chat_sessions()


@chat_router.get("/sessions/{session_id}", response_model=ChatSession)
def get_chat_session(
    session_id: int,
    db: Session = Depends(database.get_db)
) -> ChatSession:
    chat_service = ChatService(db)
    session = chat_service.get_chats_by_id(session_id)
    if not session:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Chat session not found")
    return session


@chat_router.post("/messages", response_model=ChatMessage)
def continue_message(
    message_data: ChatMessageCreate,
    db: Session = Depends(database.get_db)
) -> ChatMessage:
    chat_service = ChatService(db)
    session = chat_service.get_session(message_data.session_id)
    if not session:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    return chat_service.continue_chat(message_data)


# @chat_router.put("/sessions/{session_id}", response_model=ChatSession)
# def update_chat_session(
#     session_id: int,
#     session_data: ChatSessionUpdate,
#     db: Session = Depends(database.get_db)
# ) -> ChatSession:
#     chat_service = ChatService(db)
#     updated_session = chat_service.update_session(session_id, session_data)
#     if not updated_session:
#         from fastapi import HTTPException
#         raise HTTPException(status_code=404, detail="Chat session not found")
#     return updated_session

# @chat_router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
# def delete_chat_session(
#     session_id: int,
#     db: Session = Depends(database.get_db)
# ) -> None:
#     chat_service = ChatService(db)
#     success = chat_service.delete_session(session_id)
#     if not success:
#         from fastapi import HTTPException
#         raise HTTPException(status_code=404, detail="Chat session not found")



# @chat_router.get("/messages/session/{session_id}", response_model=List[ChatMessage])
# def get_session_messages(
#     session_id: int,
#     db: Session = Depends(database.get_db)
# ) -> List[ChatMessage]:
#     chat_service = ChatService(db)
#     session = chat_service.get_session(session_id)
#     if not session:
#         from fastapi import HTTPException
#         raise HTTPException(status_code=404, detail="Chat session not found")
#     return chat_service.get_session_messages(session_id)

@chat_router.post("/sessions/{session_id}/summary", response_model=ChatSession)
def generate_session_summary(
    session_id: int,
    db: Session = Depends(database.get_db)
) -> ChatSession:
    chat_service = ChatService(db)
    session = chat_service.get_session(session_id)
    if not session:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Chat session not found")
    return chat_service.generate_session_summary(session_id)
