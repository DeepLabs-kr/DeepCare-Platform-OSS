from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session, Session
from config import MAIN_DB_USER, MAIN_DB_PASSWORD, MAIN_DB_HOST, MAIN_DB_PORT, MAIN_DB_NAME

MAIN_DATABASE_URL = f"postgresql://{MAIN_DB_USER}:{MAIN_DB_PASSWORD}@{MAIN_DB_HOST}:{MAIN_DB_PORT}/{MAIN_DB_NAME}?client_encoding=utf8"

engine = create_engine(MAIN_DATABASE_URL,pool_recycle=14400, pool_size=5, max_overflow=20, echo=False)

# Base 클래스를 생성합니다.
Base = declarative_base()

# 세션 로컬 클래스를 구성합니다.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    session = SessionLocal()
    try:
        # this is where the "work" happens!
        yield session
        # # always commit changes!
        # session.commit()
    except:
        # if any kind of exception occurs, rollback transaction
        session.rollback()
        raise
    finally:
        session.close()

def init_db():
    """데이터베이스 테이블을 생성합니다."""
    Base.metadata.create_all(bind=engine)
        