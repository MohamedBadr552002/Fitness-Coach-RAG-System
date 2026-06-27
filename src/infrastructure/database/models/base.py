
"""
using Python to create a database model for a fitness Coaxh application using SQLAlchemy. 

The database will have three main tables: User, Conversation, and Message. Each table will have relevant fields to store user information, conversation details, and messages exchanged between the user and the assistant. Additionally, a ConversationSummary table is included to store summaries of conversations for quick reference. The models are defined using SQLAlchemy's declarative base, allowing for easy integration with a relational database such as SQLite or PostgreSQL.
 """


from sqlalchemy.ext.declarative import declarative_base

Base_schema = declarative_base()