"""User repository for database operations"""
from typing import Optional, List
from datetime import datetime
from src.models.user import User
from src.database.database_manager import DatabaseManager
from src.exceptions import DatabaseError


class UserRepository:
    """Repository for User CRUD operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize the UserRepository.
        
        Args:
            db_manager: DatabaseManager instance for database operations
        """
        self.db_manager = db_manager
    
    def create(self, user: User) -> User:
        """
        Create a new user in the database.
        
        Args:
            user: User object to create
        
        Returns:
            User: Created user with assigned user_id
        
        Raises:
            DatabaseError: If creation fails
        """
        try:
            user.validate()
            
            query = """
                INSERT INTO users (username, password_hash, role, created_at, force_password_change)
                VALUES (?, ?, ?, ?, ?)
            """
            params = (
                user.username,
                user.password_hash,
                user.role,
                user.created_at.isoformat(),
                1 if user.force_password_change else 0
            )
            
            user_id = self.db_manager.execute_command(query, params)
            user.user_id = user_id
            
            return user
        except Exception as e:
            raise DatabaseError(f"Failed to create user: {str(e)}", e)
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """
        Retrieve a user by ID.
        
        Args:
            user_id: ID of the user to retrieve
        
        Returns:
            User if found, None otherwise
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = "SELECT * FROM users WHERE user_id = ?"
            results = self.db_manager.execute_query(query, (user_id,))
            
            if not results:
                return None
            
            return self._row_to_user(results[0])
        except Exception as e:
            raise DatabaseError(f"Failed to get user by ID: {str(e)}", e)
    
    def get_by_username(self, username: str) -> Optional[User]:
        """
        Retrieve a user by username.
        
        Args:
            username: Username to search for
        
        Returns:
            User if found, None otherwise
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = "SELECT * FROM users WHERE username = ?"
            results = self.db_manager.execute_query(query, (username,))
            
            if not results:
                return None
            
            return self._row_to_user(results[0])
        except Exception as e:
            raise DatabaseError(f"Failed to get user by username: {str(e)}", e)
    
    def get_all(self) -> List[User]:
        """
        Retrieve all users.
        
        Returns:
            List of all users
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = "SELECT * FROM users ORDER BY username"
            results = self.db_manager.execute_query(query)
            
            return [self._row_to_user(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to get all users: {str(e)}", e)
    
    def update(self, user: User) -> User:
        """
        Update an existing user.
        
        Args:
            user: User object with updated data
        
        Returns:
            Updated user
        
        Raises:
            DatabaseError: If update fails
        """
        try:
            user.validate()
            
            query = """
                UPDATE users
                SET username = ?, password_hash = ?, role = ?, force_password_change = ?
                WHERE user_id = ?
            """
            params = (
                user.username,
                user.password_hash,
                user.role,
                1 if user.force_password_change else 0,
                user.user_id
            )
            
            rows_affected = self.db_manager.execute_command(query, params)
            
            if rows_affected == 0:
                raise DatabaseError(f"User with ID {user.user_id} not found", None)
            
            return user
        except Exception as e:
            raise DatabaseError(f"Failed to update user: {str(e)}", e)
    
    def delete(self, user_id: int) -> bool:
        """
        Delete a user by ID.
        
        Args:
            user_id: ID of the user to delete
        
        Returns:
            True if deleted, False if not found
        
        Raises:
            DatabaseError: If deletion fails
        """
        try:
            query = "DELETE FROM users WHERE user_id = ?"
            rows_affected = self.db_manager.execute_command(query, (user_id,))
            
            return rows_affected > 0
        except Exception as e:
            raise DatabaseError(f"Failed to delete user: {str(e)}", e)
    
    def _row_to_user(self, row: dict) -> User:
        """
        Convert a database row to a User object.
        
        Args:
            row: Dictionary representing a database row
        
        Returns:
            User object
        """
        return User(
            user_id=row['user_id'],
            username=row['username'],
            password_hash=row['password_hash'],
            role=row['role'],
            created_at=datetime.fromisoformat(row['created_at']),
            force_password_change=bool(row.get('force_password_change', 0))
        )
