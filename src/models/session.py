"""Session data model for user authentication"""
from datetime import datetime
from typing import Optional
import uuid
from src.models.user import User


class Session:
    """Represents an active user session"""
    
    def __init__(
        self,
        user: User,
        session_id: Optional[str] = None,
        login_time: Optional[datetime] = None,
        is_active: bool = True
    ):
        """
        Initialize a new session.
        
        Args:
            user: The authenticated user
            session_id: Unique session identifier (generated if not provided)
            login_time: Time of login (current time if not provided)
            is_active: Whether the session is currently active
        """
        self.session_id = session_id or str(uuid.uuid4())
        self.user = user
        self.login_time = login_time or datetime.now()
        self.is_active = is_active
    
    def deactivate(self) -> None:
        """Deactivate the session (logout)"""
        self.is_active = False
    
    def __repr__(self) -> str:
        status = "active" if self.is_active else "inactive"
        return f"Session(id={self.session_id[:8]}..., user={self.user.username}, status={status})"
