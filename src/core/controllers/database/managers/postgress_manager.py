"""
This script for PostgresManager is a concrete implementation of the DatabaseInterface abstract base class. It provides methods to connect to a PostgreSQL database, execute queries, and perform CRUD operations (Create, Read, Update, Delete) on the database.
"""
from datetime import datetime, timedelta
from typing import List

import logging
from sqlalchemy import create_engine, insert, text, update, delete
from sqlalchemy.orm import Session
from sqlalchemy_utils import database_exists, create_database

from ..db_interace import DatabaseInterface
from src.infrastructure import User, Conversation, Message, Base_schema
from src.core.utils.authentication import AuthManager



logger = logging.getLogger(__name__)



class PostgresManager(DatabaseInterface):
    def __init__(self, database_url: str):
        self.DATABASE_URL = database_url
        self.engine = create_engine(self.DATABASE_URL, echo=False)

        self.connect()
        self.create_tables()

    def _get_model_for_table(self, table: str):
        table_name = table.lower().strip()
        mapping = {
            "user": User,
            "users": User,
            "conversation": Conversation,
            "conversations": Conversation,
            "message": Message,
            "messages": Message,
        }
        if table_name not in mapping:
            raise ValueError(f"Unsupported table: {table}")
        return mapping[table_name]

    def _prepare_insert_data(self, table: str, data: dict) -> dict:
        prepared_data = dict(data)
        table_name = table.lower().strip()

        if table_name in {"user", "users"} and "password" in prepared_data:
            prepared_data["hashed_password"] = AuthManager.hash_password(prepared_data.pop("password"))

        if table_name in {"user", "users"} and "body_desc" not in prepared_data:
            prepared_data["body_desc"] = ""

        if table_name in {"conversation", "conversations"} and prepared_data.get("start_time") == "NOW()":
            prepared_data["start_time"] = datetime.utcnow()

        if table_name in {"message", "messages"} and prepared_data.get("timestamp") == "NOW()":
            prepared_data["timestamp"] = datetime.utcnow()

        return prepared_data

    def connect(self) -> None:
        """
        Establish a connection to the PostgreSQL database.
        """
        try:
            # Check if the database exists, if not, create it
            if not database_exists(self.engine.url):
                create_database(self.engine.url)
                logger.info("Database created at %s", self.DATABASE_URL)
            else:
                logger.info("Database already exists at %s", self.DATABASE_URL)

            # Test the connection
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
                logger.info("Successfully connected to the PostgreSQL database.")
        except Exception as e:
            logger.error("Error connecting to the PostgreSQL database: %s", e)
            raise

    
    def disconnect(self) -> None:
        """
        Close the connection to the database.
        """
        try:
            self.engine.dispose()
            logger.info("Successfully disconnected from the PostgreSQL database.")
        except Exception as e:
            logger.error("Error disconnecting from the PostgreSQL database: %s", e)
            raise

        
    def create_tables(self):
        """Create all database tables."""
        Base_schema.metadata.create_all(self.engine)

    
    def execute_query(self, query: str) -> List[dict]:
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text(query))
                results_list = [dict(row) for row in result.mappings()]
                return results_list
        except Exception as e:
            logger.error("Error executing query: %s", e)
            raise

    
    def insert(self, table: str, data: dict) -> None:
        model = self._get_model_for_table(table)
        prepared_data = self._prepare_insert_data(table, data)

        # Use a database connection block
        with self.engine.connect() as connection:
            stmt = insert(model.__table__)
            connection.execute(stmt, prepared_data)
            connection.commit()



    
    def update(self, table: str, data: dict, condition: str) -> None:
        model = self._get_model_for_table(table)

        with self.engine.connect() as connection:
            stmt = update(model.__table__).where(text(condition)).values(**data)
            connection.execute(stmt)
            connection.commit()

    
    def delete(self, table: str, condition: str) -> None:
        model = self._get_model_for_table(table)

        with self.engine.connect() as connection:
            stmt = delete(model.__table__).where(text(condition))
            connection.execute(stmt)
            
            # Explicitly commit the transaction
            connection.commit()



    
    def get_db(self):
        """Get database session generator."""
        try:
            session = Session(self.engine)
            yield session
        finally:
            session.close()

    
    def get_session(self) -> Session:
        """Get a single database session."""
        return Session(self.engine)

    # ============ USER OPERATIONS ============

    
    def create_user(self, username: str, email: str, password: str, phone: str = None, age: int = None) -> User:
        """Create a new user with hashed password."""

        self.insert("user", {"username": username, "email": email, "password": password, "phone": phone, "age": age})
        return self.get_user_by_username(username)

    
    def get_user_by_id(self, user_id: int) -> User:
        """Retrieve user by ID."""
        users = self.execute_query(f"SELECT * FROM users WHERE id = {user_id}")
        return users[0] if users else None

    
    def get_user_by_username(self, username: str) -> User:
        users = self.execute_query(f"SELECT * FROM users WHERE username = '{username}'")
        return users[0] if users else None

    
    def get_user_by_email(self, email: str) -> User:
        """Retrieve user by email."""
        users = self.execute_query(f"SELECT * FROM users WHERE email = '{email}'")
        return users[0] if users else None

    
    
    def authenticate_user(self, username: str, password: str) -> User:
        """Authenticate user with username and password. Returns user if valid, None otherwise."""
        user = self.get_user_by_username(username)
        if user and AuthManager.verify_password(password, user.get('hashed_password') or user.get('password')):
            return user
        return None

    
    def update_user_last_login(self, user_id: int):
        """Update user's last login timestamp."""
        self.update("user", {"last_login": "NOW()"}, f"id = {user_id}")



    
    def update_user(self, user_id: int, **kwargs) -> User:
        """Update user information."""
        self.update("user", kwargs, f"id = {user_id}")

    
    def delete_user(self, user_id: int) -> bool:
        """Delete user and associated data."""
        if self.get_user_by_id(user_id):
            self.delete("user", f"id = {user_id}")
            return True
        return False

    
    def get_all_users(self, skip: int = 0, limit: int = 100):
        """Get all users with pagination."""
        return self.execute_query(f"SELECT * FROM users OFFSET {skip} LIMIT {limit}")
    

    # ============ CONVERSATION OPERATIONS ============

    
    def get_conversation(self, conversation_id: str) -> Conversation:
        """Retrieve a conversation by ID with eager loaded messages."""
        session = self.get_session()
        try:
            conversation = session.query(Conversation).filter(Conversation.conversation_id == conversation_id).first()
            if conversation:
                # Eager load messages
                conversation.messages = session.query(Message).filter(Message.conversation_id == conversation_id).all()
            return conversation
        finally:
            session.close()
    

    
    def create_conversation(self, conversation_id: str, user_id: int) -> Conversation:
        """Create a new conversation."""
        self.insert("conversation", {"conversation_id": conversation_id, "user_id": user_id, "start_time": "NOW()"})
        return self.get_conversation(conversation_id)
    
    
    def get_conversations(self, user_id: int = None, skip: int = 0, limit: int = 100):
        """Retrieve conversations with eager loaded messages, optionally filtered by user."""
        session = self.get_session()
        try:
            query = session.query(Conversation)
            if user_id is not None:
                query = query.filter(Conversation.user_id == user_id)
            conversations = query.offset(skip).limit(limit).all()
            for conversation in conversations:
                conversation.messages = session.query(Message).filter(Message.conversation_id == conversation.id).all()
            return conversations
        finally:
            session.close()

    
    def get_active_conversations(self, user_id: int = None):
        """Get currently active conversations with eager loaded messages."""
        session = self.get_session()
        try:
            query = session.query(Conversation).filter(Conversation.end_time == None)
            if user_id is not None:
                query = query.filter(Conversation.user_id == user_id)
            conversations = query.all()
            for conversation in conversations:
                conversation.messages = session.query(Message).filter(Message.conversation_id == conversation.id).all()
            return conversations
        finally:
            session.close()

    
    def update_conversation_end_time(self, conversation_id: str) -> Conversation:
        """Mark conversation as ended."""
        session = self.get_session()
        try:
            conversation = session.query(Conversation).filter(Conversation.conversation_id == conversation_id).first()
            if conversation:
                conversation.end_time = datetime.utcnow()
                session.commit()
            return conversation
        finally:
            session.close()


    
    def update_conversation(self, conversation_id: str, **kwargs) -> Conversation:
        """Update conversation fields."""
        session = self.get_session()
        try:
            conversation = session.query(Conversation).filter(Conversation.conversation_id == conversation_id).first()
            if conversation:
                for key, value in kwargs.items():
                    setattr(conversation, key, value)
                session.commit()
            return conversation
        finally:
            session.close()

    
    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation and its messages."""
        session = self.get_session()
        try:
            conversation = session.query(Conversation).filter(Conversation.conversation_id == conversation_id).first()
            if conversation:
                session.delete(conversation)
                session.commit()
                return True
            return False
        finally:
            session.close()

    # ============ MESSAGE OPERATIONS ============
    
    def add_message_to_conversation(self, conversation_id: str, sender: str, content: str, urgency: str = None) -> Message:
        """Add a message to a conversation."""
        session = self.get_session()
        try:
            message = Message(conversation_id=conversation_id, sender=sender, content=content, urgency=urgency)
            session.add(message)
            session.commit()
            session.refresh(message)
            return session.query(Message).filter(Message.id == message.id).one()
        finally:
            session.close()

    def get_conversation_messages(self, conversation_id: str, limit: int = 100) -> list:
        """Retrieve messages from a conversation."""
        session = self.get_session()
        try:
            messages = session.query(Message).filter(Message.conversation_id == conversation_id).limit(limit).all()
            return messages
        finally:
            session.close()

    def get_recent_messages(self, conversation_id: str, limit: int = 50) -> list:
        """Get most recent messages from a conversation."""
        session = self.get_session()
        try:
            messages = session.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.timestamp.desc()).limit(limit).all()
            return messages
        finally:
            session.close()

    
    def delete_message(self, message_id: int) -> bool:
        """Delete a single message."""
        session = self.get_session()
        try:
            message = session.query(Message).filter(Message.id == message_id).first()
            if message:
                session.delete(message)
                session.commit()
                return True
            return False
        finally:
            session.close()

    
    def delete_old_messages(self, days: int = 30) -> int:
        """Delete messages older than specified days."""
        session = self.get_session()
        try:
            old_messages = session.query(Message).filter(Message.timestamp < (datetime.now() - timedelta(days=days))).all()
            for message in old_messages:
                session.delete(message)
            session.commit()
            return len(old_messages)
        finally:
            session.close()


    
