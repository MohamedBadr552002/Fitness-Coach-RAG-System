"""
This module defines the abstract base class for database interfaces. It provides a blueprint for implementing various database operations, ensuring consistency and standardization across different database implementations.
"""

from abc import ABC, abstractmethod
import datetime
from typing import List

from requests import Session
from src.infrastructure import User, Conversation, Message 

class DatabaseInterface(ABC):
    """
    Abstract base class for database interfaces. This class defines the methods that any concrete database implementation must provide.
    """

    @abstractmethod
    def connect(self) -> None:
        """
        Establish a connection to the database.
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """
        Close the connection to the database.
        """
        pass

    @abstractmethod
    def execute_query(self, query: str) -> List[dict]:
        """
        Execute a given SQL query and return the results as a list of dictionaries.

        :param query: The SQL query to be executed.
        :return: A list of dictionaries representing the query results.
        """
        pass

    @abstractmethod
    def insert(self, table: str, data: dict) -> None:
        """
        Insert a new record into the specified table.

        :param table: The name of the table where the record will be inserted.
        :param data: A dictionary containing the column-value pairs for the new record.
        """
        pass

    @abstractmethod
    def update(self, table: str, data: dict, condition: str) -> None:
        """
        Update existing records in the specified table based on a condition.

        :param table: The name of the table where records will be updated.
        :param data: A dictionary containing the column-value pairs for the update.
        :param condition: A string representing the condition to identify which records to update.
        """
        pass

    @abstractmethod
    def delete(self, table: str, condition: str) -> None:
        """
        Delete records from the specified table based on a condition.

        :param table: The name of the table from which records will be deleted.
        :param condition: A string representing the condition to identify which records to delete.
        """
        pass
    
    @abstractmethod
    def create_tables(self):
        """Create all database tables."""
        pass
    
    @abstractmethod
    def get_db(self):
        """Get database session generator."""
        pass

    @abstractmethod
    def get_session(self) -> Session:
        """Get a single database session."""
        pass

    # ============ USER OPERATIONS ============

    @abstractmethod
    def create_user(self, username: str, email: str, password: str, phone: str = None, age: int = None) -> User:
        """Create a new user with hashed password."""
        pass
    
    @abstractmethod
    def get_user_by_id(self, user_id: int) -> User:
        """Retrieve user by ID."""
        pass

    @abstractmethod
    def get_user_by_username(self, username: str) -> User:
       pass

    @abstractmethod
    def get_user_by_email(self, email: str) -> User:
        """Retrieve user by email."""
        pass
    
    
    @abstractmethod
    def authenticate_user(self, username: str, password: str) -> User:
        """Authenticate user with username and password. Returns user if valid, None otherwise."""
        pass

    @abstractmethod
    def update_user_last_login(self, user_id: int):
        """Update user's last login timestamp."""
        pass


    @abstractmethod
    def update_user(self, user_id: int, **kwargs) -> User:
        """Update user information."""
        pass

    @abstractmethod
    def delete_user(self, user_id: int) -> bool:
        """Delete user and associated data."""
        pass

    @abstractmethod
    def get_all_users(self, skip: int = 0, limit: int = 100):
        """Get all users with pagination."""
        pass

    # ============ CONVERSATION OPERATIONS ============

    @abstractmethod
    def get_conversation(self, conversation_id: str) -> Conversation:
        """Retrieve a conversation by ID with eager loaded messages."""
        pass
    

    @abstractmethod
    def create_conversation(self, conversation_id: str, user_id: int) -> Conversation:
        """Create a new conversation."""
        pass
    
    @abstractmethod
    def get_conversations(self, user_id: int = None, skip: int = 0, limit: int = 100):
        """Retrieve conversations with eager loaded messages, optionally filtered by user."""
        pass
    
    @abstractmethod
    def get_active_conversations(self, user_id: int = None):
        """Get currently active conversations with eager loaded messages."""
        pass

    @abstractmethod
    def update_conversation_end_time(self, conversation_id: str) -> Conversation:
        """Mark conversation as ended."""
        pass


    @abstractmethod
    def update_conversation(self, conversation_id: str, **kwargs) -> Conversation:
        """Update conversation fields."""
        pass

    @abstractmethod
    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation and its messages."""
        pass

    # ============ MESSAGE OPERATIONS ============
    @abstractmethod
    def add_message_to_conversation(self, conversation_id: str, sender: str, content: str, urgency: str = None) -> Message:
        """Add a message to a conversation."""
        pass

    @abstractmethod
    def get_conversation_messages(self, conversation_id: str, limit: int = 100) -> list:
        """Retrieve messages from a conversation."""
        pass

    @abstractmethod
    def get_recent_messages(self, conversation_id: str, limit: int = 50) -> list:
        """Get most recent messages from a conversation."""
        pass

    @abstractmethod
    def delete_message(self, message_id: int) -> bool:
        """Delete a single message."""
        pass

    @abstractmethod
    def delete_old_messages(self, days: int = 30) -> int:
        """Delete messages older than specified days."""
        pass

    # ============ SUMMARY OPERATIONS ============
    # @abstractmethod
    # def add_summary_to_conversation(self, conversation_id: str, summary: str):
    #     """Add a summary to a conversation."""
    #     pass
    
    # @abstractmethod
    # def get_conversation_summary(self, conversation_id: str):
    #     """Get the latest summary of a conversation."""
    #     pass

    # @abstractmethod
    # def update_conversation_summary(self, conversation_id: str, summary: str):
    #     """Update the summary of a conversation."""
    #     pass

    # @abstractmethod
    # def get_conversation_summary(self, conversation_id: str):
    #     """Retrieve the summary for a conversation."""
    #     pass


    # @abstractmethod
    # def get_active_conversations(self):
    #     """Retrieve all active conversations."""
    #     pass
    
    # @abstractmethod
    # def delete_conversation(self, conversation_id: str):
    #     """Delete a conversation by its ID."""
    #     pass