from sqlalchemy import create_engine, Column, String, Text, Integer, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

from app.paths import DB_PATH_STR

# ----------- Database Setup ----------- #
# Ensure data dir exists (DB lives in data/garagebot.db)
from pathlib import Path
Path(DB_PATH_STR).parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(f"sqlite:///{DB_PATH_STR}", connect_args={"check_same_thread": False})
Session = sessionmaker(bind=engine)
Base = declarative_base()

# ----------- Chat & Session Tables ----------- #
class ChatSession(Base):
    __tablename__ = 'chat_sessions'
    id = Column(Integer, primary_key=True)
    username = Column(String(100))
    session_name = Column(String(100), default="محادثة بدون عنوان")
    created_at = Column(DateTime, default=datetime.utcnow)
    messages = relationship("ChatHistory", back_populates="session", cascade="all, delete-orphan")

class ChatHistory(Base):
    __tablename__ = 'chat_history'
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey('chat_sessions.id'))
    role = Column(String(10))  # user or assistant
    message = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    session = relationship("ChatSession", back_populates="messages")

# ----------- Damage Tables ----------- #
class DamageReport(Base):
    __tablename__ = 'damage_reports'
    id = Column(Integer, primary_key=True)
    username = Column(String(100))
    session_id = Column(Integer)
    part = Column(String(100))
    confidence = Column(Float)
    image_path = Column(String(255))
    timestamp = Column(DateTime, default=datetime.utcnow)

# ----------- Init DB ----------- #
def init_db():
    Base.metadata.create_all(engine)

# ----------- Chat Functions ----------- #
def create_chat_session(username, session_name="محادثة جديدة"):
    session = Session()
    new_session = ChatSession(username=username, session_name=session_name)
    session.add(new_session)
    session.commit()
    session_id = new_session.id
    session.close()
    return session_id

def get_user_sessions(username):
    session = Session()
    sessions = session.query(ChatSession).filter_by(username=username).order_by(ChatSession.created_at.desc()).all()
    session.close()
    return sessions

def add_message_to_session(session_id, role, message):
    session = Session()
    chat = ChatHistory(session_id=session_id, role=role, message=message)
    session.add(chat)
    session.commit()
    session.close()

def get_session_history(session_id):
    session = Session()
    history = session.query(ChatHistory).filter_by(session_id=session_id).order_by(ChatHistory.timestamp).all()
    session.close()
    return [{"role": h.role, "content": h.message} for h in history]

# ----------- Damage Functions ----------- #
def save_damage_report(session_id, username, part, confidence, image_path=None):
    session = Session()
    report = DamageReport(session_id=session_id, username=username, part=part, confidence=confidence, image_path=image_path)
    session.add(report)
    session.commit()
    session.close()

def get_damage_reports(username):
    session = Session()
    reports = session.query(DamageReport).filter_by(username=username).order_by(DamageReport.timestamp.desc()).all()
    session.close()
    return reports

# ----------- Delete and Utility Functions ----------- #
def clear_user_sessions(username):
    session = Session()
    user_sessions = session.query(ChatSession).filter_by(username=username).all()
    for s in user_sessions:
        session.delete(s)
    session.commit()
    session.close()

def get_latest_session_id(username):
    session = Session()
    latest = session.query(ChatSession).filter_by(username=username).order_by(ChatSession.created_at.desc()).first()
    session.close()
    return latest.id if latest else None
def delete_session(session_id):
    session = Session()
    session_obj = session.query(ChatSession).filter_by(id=session_id).first()
    if session_obj:
        session.delete(session_obj)
        session.commit()
    session.close()
def update_session_title(session_id, new_title):
    session = Session()
    session_obj = session.query(ChatSession).filter_by(id=session_id).first()
    if session_obj:
        session_obj.session_name = new_title
        session.commit()
    session.close()