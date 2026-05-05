"""Unit tests for AuthenticationService"""
import unittest
import os
import tempfile
from src.services.authentication_service import AuthenticationService
from src.database.database_manager import DatabaseManager
from src.database.user_repository import UserRepository
from src.models.user import User
from src.exceptions import BusinessLogicError


class TestAuthenticationService(unittest.TestCase):
    """Test cases for AuthenticationService"""
    
    def setUp(self):
        """Set up test database and service"""
        # Create temporary database
        self.db_fd, self.db_path = tempfile.mkstemp()
        self.db_manager = DatabaseManager(self.db_path)
        self.db_manager.initialize_database()
        
        # Create repositories and service
        self.user_repository = UserRepository(self.db_manager)
        self.auth_service = AuthenticationService(self.user_repository)
        
        # Create test user
        self.test_password = "test_password123"
        self.test_user = User(
            username="testuser",
            password_hash=self.auth_service.hash_password(self.test_password),
            role="cashier"
        )
        self.test_user = self.user_repository.create(self.test_user)
    
    def tearDown(self):
        """Clean up test database"""
        # Close database connection first
        self.db_manager.close_connection()
        os.close(self.db_fd)
        os.unlink(self.db_path)
    
    def test_hash_password_creates_hash(self):
        """Test that hash_password creates a hashed password"""
        password = "my_secure_password"
        hashed = self.auth_service.hash_password(password)
        
        # Hash should not be the same as plain password
        self.assertNotEqual(password, hashed)
        # Hash should be a non-empty string
        self.assertIsInstance(hashed, str)
        self.assertTrue(len(hashed) > 0)
    
    def test_hash_password_produces_different_hashes(self):
        """Test that same password produces different hashes (salt)"""
        password = "same_password"
        hash1 = self.auth_service.hash_password(password)
        hash2 = self.auth_service.hash_password(password)
        
        # Different hashes due to different salts
        self.assertNotEqual(hash1, hash2)
    
    def test_hash_password_empty_raises_error(self):
        """Test that hashing empty password raises error"""
        with self.assertRaises(BusinessLogicError) as context:
            self.auth_service.hash_password("")
        
        self.assertIn("Password cannot be empty", str(context.exception))
    
    def test_verify_password_correct_password(self):
        """Test that verify_password returns True for correct password"""
        password = "correct_password"
        hashed = self.auth_service.hash_password(password)
        
        result = self.auth_service.verify_password(password, hashed)
        self.assertTrue(result)
    
    def test_verify_password_incorrect_password(self):
        """Test that verify_password returns False for incorrect password"""
        password = "correct_password"
        hashed = self.auth_service.hash_password(password)
        
        result = self.auth_service.verify_password("wrong_password", hashed)
        self.assertFalse(result)
    
    def test_verify_password_invalid_hash(self):
        """Test that verify_password handles invalid hash gracefully"""
        result = self.auth_service.verify_password("password", "invalid_hash")
        self.assertFalse(result)
    
    def test_login_success_with_valid_credentials(self):
        """Test successful login with valid credentials"""
        session = self.auth_service.login(self.test_user.username, self.test_password)
        
        self.assertIsNotNone(session)
        self.assertEqual(session.user.username, self.test_user.username)
        self.assertEqual(session.user.role, self.test_user.role)
        self.assertTrue(session.is_active)
        self.assertIsNotNone(session.session_id)
    
    def test_login_failure_with_invalid_username(self):
        """Test login failure with non-existent username"""
        with self.assertRaises(BusinessLogicError) as context:
            self.auth_service.login("nonexistent_user", "password")
        
        self.assertIn("Invalid username or password", str(context.exception))
    
    def test_login_failure_with_invalid_password(self):
        """Test login failure with incorrect password"""
        with self.assertRaises(BusinessLogicError) as context:
            self.auth_service.login(self.test_user.username, "wrong_password")
        
        self.assertIn("Invalid username or password", str(context.exception))
    
    def test_login_failure_with_empty_username(self):
        """Test login failure with empty username"""
        with self.assertRaises(BusinessLogicError) as context:
            self.auth_service.login("", "password")
        
        self.assertIn("Username cannot be empty", str(context.exception))
    
    def test_login_failure_with_empty_password(self):
        """Test login failure with empty password"""
        with self.assertRaises(BusinessLogicError) as context:
            self.auth_service.login(self.test_user.username, "")
        
        self.assertIn("Password cannot be empty", str(context.exception))
    
    def test_logout_success(self):
        """Test successful logout"""
        session = self.auth_service.login(self.test_user.username, self.test_password)
        
        result = self.auth_service.logout(session)
        
        self.assertTrue(result)
        self.assertFalse(session.is_active)
    
    def test_logout_inactive_session(self):
        """Test logout of already inactive session"""
        session = self.auth_service.login(self.test_user.username, self.test_password)
        self.auth_service.logout(session)
        
        # Try to logout again
        result = self.auth_service.logout(session)
        
        self.assertFalse(result)
    
    def test_get_current_user_active_session(self):
        """Test getting current user from active session"""
        session = self.auth_service.login(self.test_user.username, self.test_password)
        
        user = self.auth_service.get_current_user(session)
        
        self.assertIsNotNone(user)
        self.assertEqual(user.username, self.test_user.username)
        self.assertEqual(user.role, self.test_user.role)
    
    def test_get_current_user_inactive_session(self):
        """Test getting current user from inactive session returns None"""
        session = self.auth_service.login(self.test_user.username, self.test_password)
        self.auth_service.logout(session)
        
        user = self.auth_service.get_current_user(session)
        
        self.assertIsNone(user)
    
    def test_multiple_sessions_for_same_user(self):
        """Test that multiple sessions can be created for the same user"""
        session1 = self.auth_service.login(self.test_user.username, self.test_password)
        session2 = self.auth_service.login(self.test_user.username, self.test_password)
        
        # Different session IDs
        self.assertNotEqual(session1.session_id, session2.session_id)
        
        # Both sessions are active
        self.assertTrue(session1.is_active)
        self.assertTrue(session2.is_active)
        
        # Both sessions have the same user
        self.assertEqual(session1.user.username, session2.user.username)
    
    def test_logout_one_session_does_not_affect_other(self):
        """Test that logging out one session doesn't affect other sessions"""
        session1 = self.auth_service.login(self.test_user.username, self.test_password)
        session2 = self.auth_service.login(self.test_user.username, self.test_password)
        
        # Logout first session
        self.auth_service.logout(session1)
        
        # First session is inactive
        self.assertIsNone(self.auth_service.get_current_user(session1))
        
        # Second session is still active
        self.assertIsNotNone(self.auth_service.get_current_user(session2))


if __name__ == '__main__':
    unittest.main()
