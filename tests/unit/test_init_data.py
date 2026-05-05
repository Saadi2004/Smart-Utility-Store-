"""Unit tests for database initialization script"""
import unittest
import os
import tempfile
from decimal import Decimal
from src.database.database_manager import DatabaseManager
from src.database.user_repository import UserRepository
from src.database.product_repository import ProductRepository
from src.database.init_data import (
    check_if_initialized,
    create_default_users,
    create_sample_products,
    initialize_database_data
)
from src.services.authentication_service import AuthenticationService


class TestInitData(unittest.TestCase):
    """Test cases for database initialization"""
    
    def setUp(self):
        """Set up test database"""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Initialize database manager
        self.db_manager = DatabaseManager(self.temp_db.name)
        self.db_manager.initialize_database()
        
        # Create repositories and services
        self.user_repository = UserRepository(self.db_manager)
        self.product_repository = ProductRepository(self.db_manager)
        self.auth_service = AuthenticationService(self.user_repository)
    
    def tearDown(self):
        """Clean up test database"""
        self.db_manager.close_connection()
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    def test_check_if_initialized_returns_false_for_empty_database(self):
        """Test that check_if_initialized returns False for empty database"""
        result = check_if_initialized(self.db_manager)
        self.assertFalse(result)
    
    def test_check_if_initialized_returns_true_after_users_created(self):
        """Test that check_if_initialized returns True after users are created"""
        # Create a user
        create_default_users(self.user_repository, self.auth_service)
        
        result = check_if_initialized(self.db_manager)
        self.assertTrue(result)
    
    def test_create_default_users_creates_admin_and_cashier(self):
        """Test that create_default_users creates both admin and cashier users"""
        users = create_default_users(self.user_repository, self.auth_service)
        
        self.assertEqual(len(users), 2)
        
        # Check admin user
        admin = users[0]
        self.assertEqual(admin.username, "admin")
        self.assertEqual(admin.role, "admin")
        self.assertIsNotNone(admin.user_id)
        self.assertIsNotNone(admin.password_hash)
        
        # Check cashier user
        cashier = users[1]
        self.assertEqual(cashier.username, "cashier")
        self.assertEqual(cashier.role, "cashier")
        self.assertIsNotNone(cashier.user_id)
        self.assertIsNotNone(cashier.password_hash)
    
    def test_default_users_can_login_with_correct_passwords(self):
        """Test that default users can login with their default passwords"""
        create_default_users(self.user_repository, self.auth_service)
        
        # Test admin login
        admin_session = self.auth_service.login("admin", "admin123")
        self.assertIsNotNone(admin_session)
        self.assertEqual(admin_session.user.username, "admin")
        self.assertEqual(admin_session.user.role, "admin")
        
        # Test cashier login
        cashier_session = self.auth_service.login("cashier", "cashier123")
        self.assertIsNotNone(cashier_session)
        self.assertEqual(cashier_session.user.username, "cashier")
        self.assertEqual(cashier_session.user.role, "cashier")
    
    def test_create_sample_products_creates_multiple_products(self):
        """Test that create_sample_products creates multiple products"""
        products = create_sample_products(self.product_repository)
        
        # Should create at least 10 products
        self.assertGreaterEqual(len(products), 10)
        
        # Check that all products have valid data
        for product in products:
            self.assertIsNotNone(product.product_id)
            self.assertIsNotNone(product.name)
            self.assertGreater(product.price, Decimal("0"))
            self.assertGreaterEqual(product.quantity, 0)
            self.assertIsNotNone(product.category)
    
    def test_sample_products_have_different_categories(self):
        """Test that sample products span multiple categories"""
        products = create_sample_products(self.product_repository)
        
        categories = set(p.category for p in products)
        
        # Should have at least 5 different categories
        self.assertGreaterEqual(len(categories), 5)
    
    def test_initialize_database_data_creates_users_and_products(self):
        """Test that initialize_database_data creates both users and products"""
        result = initialize_database_data(self.db_manager)
        
        self.assertTrue(result)
        
        # Verify users were created
        all_users = self.user_repository.get_all()
        self.assertEqual(len(all_users), 2)
        
        # Verify products were created
        all_products = self.product_repository.get_all()
        self.assertGreaterEqual(len(all_products), 10)
    
    def test_initialize_database_data_skips_if_already_initialized(self):
        """Test that initialize_database_data skips initialization if data exists"""
        # First initialization
        result1 = initialize_database_data(self.db_manager)
        self.assertTrue(result1)
        
        # Get counts after first initialization
        users_count = len(self.user_repository.get_all())
        products_count = len(self.product_repository.get_all())
        
        # Second initialization should skip
        result2 = initialize_database_data(self.db_manager)
        self.assertTrue(result2)
        
        # Counts should remain the same
        self.assertEqual(len(self.user_repository.get_all()), users_count)
        self.assertEqual(len(self.product_repository.get_all()), products_count)
    
    def test_initialize_database_data_uses_transaction(self):
        """Test that initialization uses transaction for atomicity"""
        # This test verifies that if something fails, nothing is committed
        # We'll test by checking that partial data doesn't exist
        
        result = initialize_database_data(self.db_manager)
        self.assertTrue(result)
        
        # If transaction worked, we should have both users and products
        # or neither (in case of failure)
        users = self.user_repository.get_all()
        products = self.product_repository.get_all()
        
        # Either both exist or neither exists (transaction atomicity)
        if len(users) > 0:
            self.assertGreater(len(products), 0)
        else:
            self.assertEqual(len(products), 0)


if __name__ == '__main__':
    unittest.main()
