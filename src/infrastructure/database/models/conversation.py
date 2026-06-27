import uuid
from sqlalchemy import Column, Integer, String, Text, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base_schema


class Conversation(Base_schema):
    __tablename__ = 'conversations'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    conversation_id = Column(String(255), unique=True, index=True, nullable=False)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)  # Indicates if the conversation is still active
    # [ToDO] Add more fields for conversation context, e.g., symptoms, diagnosis, etc.
    conversation_token = Column(String(255), nullable=True)  # Store the conversation token for context management
    risk_flag = Column(String(50), nullable=True)  # e.g., 'low', 'medium', 'high' based on symptom analysis


    user = relationship("User", back_populates="conversation")
    messages = relationship("Message", back_populates="conversation")
    summary = relationship("ConversationSummary", back_populates="conversation")