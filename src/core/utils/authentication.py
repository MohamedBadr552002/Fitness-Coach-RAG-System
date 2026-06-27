"""
Authentication utilities for user registration, login, and JWT token management.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
import bcrypt
from passlib.context import CryptContext
from src.config.settings import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthManager:
    """Handles user authentication operations."""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a plain text password."""
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain text password against a hashed password."""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a JWT access token.
        
        Args:
            data: Dictionary containing token claims (e.g., {"sub": user_id})
            expires_delta: Custom expiration time. Uses default if None.
            
        Returns:
            Encoded JWT token string
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(hours=24)
        
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(
            to_encode, 
            settings.SECTRETS['SECRET_KEY'], 
            algorithm=settings.SECTRETS['ALGORITHM']
        )
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Optional[dict]:
        """
        Verify and decode a JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded token data or None if invalid
        """
        try:
            payload = jwt.decode(
                token, 
                settings.SECTRETS['SECRET_KEY'], 
                algorithms=[settings.SECTRETS['ALGORITHM']]
            )
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    @staticmethod
    def create_tokens(user_id: int) -> dict:
        """
        Create both access and refresh tokens.
        
        Args:
            user_id: User ID to encode in token
            
        Returns:
            Dictionary with access_token and refresh_token
        """
        access_token_expires = timedelta(hours=24)
        refresh_token_expires = timedelta(days=7)
        
        access_token = AuthManager.create_access_token(
            data={"sub": str(user_id), "type": "access"},
            expires_delta=access_token_expires
        )
        
        refresh_token = AuthManager.create_access_token(
            data={"sub": str(user_id), "type": "refresh"},
            expires_delta=refresh_token_expires
        )
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
