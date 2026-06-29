import uuid
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base_schema



class User(Base_schema):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    id_ud = Column(String(36), default=lambda: str(uuid.uuid4()))
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    phone = Column(String(20), nullable=True)
    age = Column(Integer, nullable=True)
    body_desc = Column(Text, nullable=False, default="")  # this field will set by LLM when understand the user inbody pic


    conversation = relationship("Conversation", back_populates="user")

    def update_last_login(self):
        self.last_login = datetime.utcnow()
    
    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat(),
            "last_login": self.last_login.isoformat() if self.last_login else None
        }