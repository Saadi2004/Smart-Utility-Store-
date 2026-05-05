"""Authentication service for user login and session management"""
import bcrypt
from typing import Optional, Dict
from src.models.user import User
from src.models.session import Session
from src.database.user_repository import UserRepository
from src.exceptions import BusinessLogicError


class AuthenticationService:
    """Service for handling user authentication and session management"""
    
    def __init__(self, user_repository: UserRepository):
        """
        Initialize the AuthenticationService.
        
        Args:
            user_repository: UserRepository instance for user data access
        """
        self.user_repository = user_repository
        self._active_sessions: Dict[str, Session] = {}
    
    def hash_password(self, password: str) -> str:
        """
        Hash a plain text password using bcrypt.
        
        Args:
            password: Plain text password to hash
        
        Returns:
            Hashed password as a string
        
        Raises:
            BusinessLogicError: If password is empty
        """
        if not password or not password.strip():
            raise BusinessLogicError("Password cannot be empty")
        
        # Generate salt and hash the password
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        
        return hashed.decode('utf-8')
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify a plain text password against a hashed password.
        
        Args:
            plain_password: Plain text password to verify
            hashed_password: Hashed password to compare against
        
        Returns:
            True if password matches, False otherwise
        """
        try:
            return bcrypt.checkpw(
                plain_password.encode('utf-8'),
                hashed_password.encode('utf-8')
            )
        except Exception:
            return False
    
    def login(self, username: str, password: str) -> Session:
        """
        Authenticate a user and create a session.
        
        Args:
            username: Username for authentication
            password: Plain text password for authentication
        
        Returns:
            Session object for the authenticated user
        
        Raises:
            BusinessLogicError: If credentials are invalid
        """
        # Validate input
        if not username or not username.strip():
            raise BusinessLogicError("Username cannot be empty")
        
        if not password or not password.strip():
            raise BusinessLogicError("Password cannot be empty")
        
        # Retrieve user from database
        user = self.user_repository.get_by_username(username)
        
        if user is None:
            raise BusinessLogicError("Invalid username or password")
        
        # Verify password
        if not self.verify_password(password, user.password_hash):
            raise BusinessLogicError("Invalid username or password")
        
        # Create and store session
        session = Session(user=user)
        self._active_sessions[session.session_id] = session
        
        return session
    
    def logout(self, session: Session) -> bool:
        """
        Terminate a user session.
        
        Args:
            session: Session to terminate
        
        Returns:
            True if session was successfully terminated, False otherwise
        """
        if session.session_id in self._active_sessions:
            session.deactivate()
            del self._active_sessions[session.session_id]
            return True
        
        return False
    
    def get_current_user(self, session: Session) -> Optional[User]:
        """
        Retrieve the user associated with a session.
        
        Args:
            session: Session to get user from
        
        Returns:
            User object if session is active, None otherwise
        """
        if session.session_id in self._active_sessions and session.is_active:
            return session.user
        
        return None
