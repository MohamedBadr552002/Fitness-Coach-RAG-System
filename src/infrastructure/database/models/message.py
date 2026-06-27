import uuid
from sqlalchemy import Column, Integer, String, Text, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base_schema



class Message(Base_schema):
    __tablename__ = 'messages'
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String(255), ForeignKey('conversations.conversation_id'), nullable=False)
    sender = Column(String(50), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    # [ToDO] Add more fields for message context, e.g., urgency, etc.
    urgency = Column(String(50), nullable=True)  # e.g., 'low', 'medium', 'high' based on message content

    conversation = relationship("Conversation", back_populates="messages")

    def to_dict(self):
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "sender": self.sender,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "urgency": self.urgency
        }

