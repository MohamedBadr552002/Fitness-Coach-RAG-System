"""
Settings class for loading environment variables and application configuration.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

class settings:
    def __init__(self):
        # initiate dect variables
        self.APP ={}
        self.DB = {}
        self.SECTRETS = {}

        # Load settings from environment variables
        self.load_app_settings()
        self.load_database_settings()
        self.load_secret_settings()
    
    def load_app_settings(self):
        """
        Load application settings from environment variables.
        """
        self.APP['APP_NAME'] = os.getenv('APP_NAME', 'Fitness Coach RAG')
        self.APP['VERSION'] = os.getenv('VERSION', '1.0.0')
        self.APP['DESCRIPTION'] = os.getenv('DESCRIPTION', 'Virtual Fitness Coach')
        self.APP['DEBUG'] = os.getenv('DEBUG', 'False').lower() in ('true', '1', 't')


    def load_database_settings(self):
        """
        Load database settings from environment variables.
        """
        self.DB['DB_HOST'] = os.getenv('DB_HOST', 'localhost')
        self.DB['DB_PORT'] = int(os.getenv('DB_PORT', 5432))
        self.DB['DB_USER'] = os.getenv('DB_USER', 'user')
        self.DB['DB_PASSWORD'] = os.getenv('DB_PASSWORD', 'password')
        self.DB['DB_NAME'] = os.getenv('DB_NAME', 'database')

    def load_secret_settings(self):
        """
        Load secret settings from environment variables.
        """
        self.SECTRETS['SECRET_KEY'] = os.getenv('SECRET_KEY')
        self.SECTRETS['ALGORITHM'] = os.getenv('ALGORITHM', 'HS256')
        self.SECTRETS['ACCESS_TOKEN_EXPIRE_HOURS'] = int(os.getenv('ACCESS_TOKEN_EXPIRE_HOURS', 24))