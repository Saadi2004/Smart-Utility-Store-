"""User management service for admin operations."""
from typing import List, Optional
from src.models.user import User
from src.database.user_repository import UserRepository
from src.services.authentication_service import AuthenticationService
from src.exceptions import BusinessLogicError, ValidationError


class UserManagementService:
    """Service for managing users (admin only)."""
    
    def __init__(self, user_repository: UserRepository, auth_service: AuthenticationService):
        """
        Initialize the UserManagementService.
        
        Args:
            user_repository: UserRepository instance
            auth_service: AuthenticationService instance for password hashing
        """
        self.user_repository = user_repository
        self.auth_service = auth_service
    
    def list_all_users(self) -> List[User]:
        """
        Get all users in the system.
        
        Returns:
            List of all users
        """
        return self.user_repository.get_all()
    
    def get_user(self, user_id: int) -> Optional[User]:
        """
        Get a specific user by ID.
        
        Args:
            user_id: ID of the user
        
        Returns:
            User if found, None otherwise
        """
        return self.user_repository.get_by_id(user_id)
    
    def reset_user_password(self, user_id: int, new_password: str, admin_user: User) -> User:
        """
        Reset a user's password (admin only).
        
        Args:
            user_id: ID of the user whose password to reset
            new_password: New temporary password
            admin_user: Admin user performing the reset
        
        Returns:
            Updated user
        
        Raises:
            BusinessLogicError: If not authorized or user not found
            ValidationError: If password is invalid
        """
        # Verify admin permission
        if admin_user.role != 'admin':
            raise BusinessLogicError("Only administrators can reset passwords")
        
        # Get the user
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise BusinessLogicError(f"User with ID {user_id} not found")
        
        # Validate new password
        if not new_password or len(new_password) < 4:
            raise ValidationError("password", "Password must be at least 4 characters")
        
        # Hash the new password
        user.password_hash = self.auth_service.hash_password(new_password)
        
        # Set force password change flag
        user.force_password_change = True
        
        # Update in database
        return self.user_repository.update(user)
    
    def change_password(self, user: User, old_password: str, new_password: str) -> User:
        """
        Change a user's own password.
        
        Args:
            user: User changing their password
            old_password: Current password for verification
            new_password: New password to set
        
        Returns:
            Updated user
        
        Raises:
            BusinessLogicError: If old password is incorrect
            ValidationError: If new password is invalid
        """
        # Verify old password
        if not self.auth_service.verify_password(old_password, user.password_hash):
            raise BusinessLogicError("Current password is incorrect")
        
        # Validate new password
        if not new_password or len(new_password) < 4:
            raise ValidationError("password", "Password must be at least 4 characters")
        
        # Hash the new password
        user.password_hash = self.auth_service.hash_password(new_password)
        
        # Clear force password change flag
        user.force_password_change = False
        
        # Update in database
        return self.user_repository.update(user)
    
    def create_user(self, username: str, password: str, role: str, admin_user: User) -> User:
        """
        Create a new user (admin only).
        
        Args:
            username: Username for new user
            password: Initial password
            role: User role ('admin' or 'cashier')
            admin_user: Admin user creating the new user
        
        Returns:
            Created user
        
        Raises:
            BusinessLogicError: If not authorized or username exists
            ValidationError: If data is invalid
        """
        # Verify admin permission
        if admin_user.role != 'admin':
            raise BusinessLogicError("Only administrators can create users")
        
        # Check if username already exists
        existing_user = self.user_repository.get_by_username(username)
        if existing_user is not None:
            raise BusinessLogicError(f"Username '{username}' already exists")
        
        # Validate inputs
        if not username or len(username) < 3:
            raise ValidationError("username", "Username must be at least 3 characters")
        
        if not password or len(password) < 4:
            raise ValidationError("password", "Password must be at least 4 characters")
        
        if role not in ('admin', 'cashier'):
            raise ValidationError("role", "Role must be 'admin' or 'cashier'")
        
        # Hash password
        password_hash = self.auth_service.hash_password(password)
        
        # Create user
        new_user = User(
            username=username,
            password_hash=password_hash,
            role=role,
            force_password_change=True  # Force password change on first login
        )
        
        return self.user_repository.create(new_user)
    
    def delete_user(self, user_id: int, admin_user: User) -> bool:
        """
        Delete a user (admin only).
        
        Args:
            user_id: ID of the user to delete
            admin_user: Admin user performing the deletion
        
        Returns:
            True if deleted successfully
        
        Raises:
            BusinessLogicError: If not authorized or trying to delete self
        """
        # Verify admin permission
        if admin_user.role != 'admin':
            raise BusinessLogicError("Only administrators can delete users")
        
        # Prevent self-deletion
        if user_id == admin_user.user_id:
            raise BusinessLogicError("Cannot delete your own account")
        
        # Delete user
        success = self.user_repository.delete(user_id)
        
        if not success:
            raise BusinessLogicError(f"User with ID {user_id} not found")
        
        return success
