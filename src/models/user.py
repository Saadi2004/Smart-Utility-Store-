"""User data model"""
from datetime import datetime
from typing import Optional
from src.exceptions import ValidationError


class User:
    """Represents a system user (Admin or Cashier)"""
    
    def __init__(
        self,
        username: str,
        password_hash: str,
        role: str,
        user_id: Optional[int] = None,
        created_at: Optional[datetime] = None,
        force_password_change: bool = False
    ):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.role = role
        self.created_at = created_at or datetime.now()
        self.force_password_change = force_password_change
    
    def validate(self) -> None:
        """Validate user data"""
        if not self.username or not self.username.strip():
            raise ValidationError("username", "Username cannot be empty")
        
        if len(self.username) < 3:
            raise ValidationError("username", "Username must be at least 3 characters")
        
        if not self.password_hash or not self.password_hash.strip():
            raise ValidationError("password_hash", "Password hash cannot be empty")
        
        if self.role not in ('admin', 'cashier'):
            raise ValidationError("role", "Role must be 'admin' or 'cashier'")
    
    def __eq__(self, other) -> bool:
        """Compare users for equality"""
        if not isinstance(other, User):
            return False
        return (
            self.user_id == other.user_id and
            self.username == other.username and
            self.password_hash == other.password_hash and
            self.role == other.role
        )
    
    def __repr__(self) -> str:
        return f"User(id={self.user_id}, username='{self.username}', role='{self.role}')"
