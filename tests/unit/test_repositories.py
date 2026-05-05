"""Unit tests for repository classes"""
import unittest
import os
import tempfile
from datetime import datetime
from decimal import Decimal

from src.database.database_manager import DatabaseManager
from src.database.user_repository import UserRepository
from src.database.product_repository import ProductRepository
from src.database.sale_repository import SaleRepository
from src.models.user import User
from src.models.product import Product
from src.models.sale import Sale, SaleItem
from src.exceptions import DatabaseError


class TestUserRepository(unittest.TestCase):
    """Test cases for UserRepository"""
    
    def setUp(self):
        """Set up test database and repository"""
        self.db_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_file.close()
        
        self.db_manager = DatabaseManager(self.db_file.name)
        self.db_manager.initialize_database()
        self.repository = UserRepository(self.db_manager)
    
    def tearDown(self):
        """Clean up test database"""
        self.db_manager.close_connection()
        os.unlink(self.db_file.name)
    
    def test_create_user(self):
        """Test creating a user"""
        user = User(
            username="testuser",
            password_hash="hashed_password",
            role="admin"
        )
        
        created_user = self.repository.create(user)
        
        self.assertIsNotNone(created_user.user_id)
        self.assertEqual(created_user.username, "testuser")
        self.assertEqual(created_user.role, "admin")
    
    def test_get_user_by_id(self):
        """Test retrieving a user by ID"""
        user = User(username="testuser", password_hash="hash", role="cashier")
        created_user = self.repository.create(user)
        
        retrieved_user = self.repository.get_by_id(created_user.user_id)
        
        self.assertIsNotNone(retrieved_user)
        self.assertEqual(retrieved_user.user_id, created_user.user_id)
        self.assertEqual(retrieved_user.username, "testuser")
    
    def test_get_user_by_id_not_found(self):
        """Test retrieving a non-existent user"""
        result = self.repository.get_by_id(9999)
        self.assertIsNone(result)
    
    def test_get_user_by_username(self):
        """Test retrieving a user by username"""
        user = User(username="testuser", password_hash="hash", role="admin")
        self.repository.create(user)
        
        retrieved_user = self.repository.get_by_username("testuser")
        
        self.assertIsNotNone(retrieved_user)
        self.assertEqual(retrieved_user.username, "testuser")
    
    def test_get_user_by_username_not_found(self):
        """Test retrieving a non-existent username"""
        result = self.repository.get_by_username("nonexistent")
        self.assertIsNone(result)
    
    def test_get_all_users(self):
        """Test retrieving all users"""
        user1 = User(username="user1", password_hash="hash1", role="admin")
        user2 = User(username="user2", password_hash="hash2", role="cashier")
        
        self.repository.create(user1)
        self.repository.create(user2)
        
        all_users = self.repository.get_all()
        
        self.assertEqual(len(all_users), 2)
        usernames = [u.username for u in all_users]
        self.assertIn("user1", usernames)
        self.assertIn("user2", usernames)
    
    def test_update_user(self):
        """Test updating a user"""
        user = User(username="testuser", password_hash="hash", role="cashier")
        created_user = self.repository.create(user)
        
        created_user.role = "admin"
        updated_user = self.repository.update(created_user)
        
        self.assertEqual(updated_user.role, "admin")
        
        # Verify in database
        retrieved_user = self.repository.get_by_id(created_user.user_id)
        self.assertEqual(retrieved_user.role, "admin")
    
    def test_delete_user(self):
        """Test deleting a user"""
        user = User(username="testuser", password_hash="hash", role="admin")
        created_user = self.repository.create(user)
        
        result = self.repository.delete(created_user.user_id)
        
        self.assertTrue(result)
        
        # Verify deletion
        retrieved_user = self.repository.get_by_id(created_user.user_id)
        self.assertIsNone(retrieved_user)
    
    def test_delete_nonexistent_user(self):
        """Test deleting a non-existent user"""
        result = self.repository.delete(9999)
        self.assertFalse(result)


class TestProductRepository(unittest.TestCase):
    """Test cases for ProductRepository"""
    
    def setUp(self):
        """Set up test database and repository"""
        self.db_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_file.close()
        
        self.db_manager = DatabaseManager(self.db_file.name)
        self.db_manager.initialize_database()
        self.repository = ProductRepository(self.db_manager)
    
    def tearDown(self):
        """Clean up test database"""
        self.db_manager.close_connection()
        os.unlink(self.db_file.name)
    
    def test_create_product(self):
        """Test creating a product"""
        product = Product(
            name="Test Product",
            price=Decimal("10.99"),
            quantity=50,
            category="Electronics"
        )
        
        created_product = self.repository.create(product)
        
        self.assertIsNotNone(created_product.product_id)
        self.assertEqual(created_product.name, "Test Product")
        self.assertEqual(created_product.price, Decimal("10.99"))
        self.assertEqual(created_product.quantity, 50)
    
    def test_get_product_by_id(self):
        """Test retrieving a product by ID"""
        product = Product(name="Test", price=Decimal("5.00"), quantity=10, category="Food")
        created_product = self.repository.create(product)
        
        retrieved_product = self.repository.get_by_id(created_product.product_id)
        
        self.assertIsNotNone(retrieved_product)
        self.assertEqual(retrieved_product.product_id, created_product.product_id)
        self.assertEqual(retrieved_product.name, "Test")
    
    def test_get_product_by_id_not_found(self):
        """Test retrieving a non-existent product"""
        result = self.repository.get_by_id(9999)
        self.assertIsNone(result)
    
    def test_get_all_products(self):
        """Test retrieving all products"""
        product1 = Product(name="Product A", price=Decimal("10.00"), quantity=5, category="Cat1")
        product2 = Product(name="Product B", price=Decimal("20.00"), quantity=10, category="Cat2")
        
        self.repository.create(product1)
        self.repository.create(product2)
        
        all_products = self.repository.get_all()
        
        self.assertEqual(len(all_products), 2)
        names = [p.name for p in all_products]
        self.assertIn("Product A", names)
        self.assertIn("Product B", names)
    
    def test_search_products_by_name(self):
        """Test searching products by name"""
        product1 = Product(name="Apple Juice", price=Decimal("3.00"), quantity=20, category="Beverages")
        product2 = Product(name="Orange Juice", price=Decimal("3.50"), quantity=15, category="Beverages")
        product3 = Product(name="Apple Pie", price=Decimal("5.00"), quantity=10, category="Bakery")
        
        self.repository.create(product1)
        self.repository.create(product2)
        self.repository.create(product3)
        
        results = self.repository.search("Apple")
        
        self.assertEqual(len(results), 2)
        names = [p.name for p in results]
        self.assertIn("Apple Juice", names)
        self.assertIn("Apple Pie", names)
    
    def test_search_products_by_category(self):
        """Test searching products by category"""
        product1 = Product(name="Milk", price=Decimal("2.50"), quantity=30, category="Dairy")
        product2 = Product(name="Cheese", price=Decimal("4.00"), quantity=20, category="Dairy")
        product3 = Product(name="Bread", price=Decimal("2.00"), quantity=25, category="Bakery")
        
        self.repository.create(product1)
        self.repository.create(product2)
        self.repository.create(product3)
        
        results = self.repository.search("Dairy")
        
        self.assertEqual(len(results), 2)
        names = [p.name for p in results]
        self.assertIn("Milk", names)
        self.assertIn("Cheese", names)
    
    def test_search_products_no_results(self):
        """Test searching with no matching results"""
        product = Product(name="Test", price=Decimal("1.00"), quantity=5, category="Test")
        self.repository.create(product)
        
        results = self.repository.search("NonExistent")
        
        self.assertEqual(len(results), 0)
    
    def test_update_product(self):
        """Test updating a product"""
        product = Product(name="Old Name", price=Decimal("10.00"), quantity=5, category="Old")
        created_product = self.repository.create(product)
        
        created_product.name = "New Name"
        created_product.price = Decimal("15.00")
        updated_product = self.repository.update(created_product)
        
        self.assertEqual(updated_product.name, "New Name")
        self.assertEqual(updated_product.price, Decimal("15.00"))
        
        # Verify in database
        retrieved_product = self.repository.get_by_id(created_product.product_id)
        self.assertEqual(retrieved_product.name, "New Name")
        self.assertEqual(retrieved_product.price, Decimal("15.00"))
    
    def test_delete_product(self):
        """Test deleting a product"""
        product = Product(name="Test", price=Decimal("5.00"), quantity=10, category="Test")
        created_product = self.repository.create(product)
        
        result = self.repository.delete(created_product.product_id)
        
        self.assertTrue(result)
        
        # Verify deletion
        retrieved_product = self.repository.get_by_id(created_product.product_id)
        self.assertIsNone(retrieved_product)
    
    def test_delete_nonexistent_product(self):
        """Test deleting a non-existent product"""
        result = self.repository.delete(9999)
        self.assertFalse(result)


class TestSaleRepository(unittest.TestCase):
    """Test cases for SaleRepository"""
    
    def setUp(self):
        """Set up test database and repository"""
        self.db_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_file.close()
        
        self.db_manager = DatabaseManager(self.db_file.name)
        self.db_manager.initialize_database()
        self.repository = SaleRepository(self.db_manager)
        
        # Create test user and products
        self.user_repo = UserRepository(self.db_manager)
        self.product_repo = ProductRepository(self.db_manager)
        
        self.cashier = self.user_repo.create(
            User(username="cashier", password_hash="hash", role="cashier")
        )
        
        self.product1 = self.product_repo.create(
            Product(name="Product 1", price=Decimal("10.00"), quantity=100, category="Test")
        )
        self.product2 = self.product_repo.create(
            Product(name="Product 2", price=Decimal("20.00"), quantity=50, category="Test")
        )
    
    def tearDown(self):
        """Clean up test database"""
        self.db_manager.close_connection()
        os.unlink(self.db_file.name)
    
    def test_create_sale(self):
        """Test creating a sale with items"""
        items = [
            SaleItem(
                product_id=self.product1.product_id,
                product_name=self.product1.name,
                quantity=2,
                unit_price=self.product1.price,
                line_total=self.product1.price * 2
            ),
            SaleItem(
                product_id=self.product2.product_id,
                product_name=self.product2.name,
                quantity=1,
                unit_price=self.product2.price,
                line_total=self.product2.price
            )
        ]
        
        subtotal = Decimal("40.00")
        tax_amount = Decimal("4.00")
        total = Decimal("44.00")
        
        sale = Sale(
            bill_number="BILL-001",
            cashier_id=self.cashier.user_id,
            subtotal=subtotal,
            tax_amount=tax_amount,
            total=total,
            items=items
        )
        
        created_sale = self.repository.create(sale)
        
        self.assertIsNotNone(created_sale.sale_id)
        self.assertEqual(created_sale.bill_number, "BILL-001")
        self.assertEqual(len(created_sale.items), 2)
        self.assertEqual(created_sale.total, Decimal("44.00"))
        
        # Verify all items have IDs
        for item in created_sale.items:
            self.assertIsNotNone(item.sale_item_id)
            self.assertEqual(item.sale_id, created_sale.sale_id)
    
    def test_get_sale_by_id(self):
        """Test retrieving a sale by ID"""
        items = [
            SaleItem(
                product_id=self.product1.product_id,
                product_name=self.product1.name,
                quantity=1,
                unit_price=self.product1.price,
                line_total=self.product1.price
            )
        ]
        
        sale = Sale(
            bill_number="BILL-002",
            cashier_id=self.cashier.user_id,
            subtotal=Decimal("10.00"),
            tax_amount=Decimal("1.00"),
            total=Decimal("11.00"),
            items=items
        )
        
        created_sale = self.repository.create(sale)
        
        retrieved_sale = self.repository.get_by_id(created_sale.sale_id)
        
        self.assertIsNotNone(retrieved_sale)
        self.assertEqual(retrieved_sale.sale_id, created_sale.sale_id)
        self.assertEqual(retrieved_sale.bill_number, "BILL-002")
        self.assertEqual(len(retrieved_sale.items), 1)
    
    def test_get_sale_by_id_not_found(self):
        """Test retrieving a non-existent sale"""
        result = self.repository.get_by_id(9999)
        self.assertIsNone(result)
    
    def test_get_all_sales(self):
        """Test retrieving all sales"""
        sale1 = Sale(
            bill_number="BILL-003",
            cashier_id=self.cashier.user_id,
            subtotal=Decimal("10.00"),
            tax_amount=Decimal("1.00"),
            total=Decimal("11.00"),
            items=[
                SaleItem(
                    product_id=self.product1.product_id,
                    product_name=self.product1.name,
                    quantity=1,
                    unit_price=Decimal("10.00"),
                    line_total=Decimal("10.00")
                )
            ]
        )
        
        sale2 = Sale(
            bill_number="BILL-004",
            cashier_id=self.cashier.user_id,
            subtotal=Decimal("20.00"),
            tax_amount=Decimal("2.00"),
            total=Decimal("22.00"),
            items=[
                SaleItem(
                    product_id=self.product2.product_id,
                    product_name=self.product2.name,
                    quantity=1,
                    unit_price=Decimal("20.00"),
                    line_total=Decimal("20.00")
                )
            ]
        )
        
        self.repository.create(sale1)
        self.repository.create(sale2)
        
        all_sales = self.repository.get_all()
        
        self.assertEqual(len(all_sales), 2)
        bill_numbers = [s.bill_number for s in all_sales]
        self.assertIn("BILL-003", bill_numbers)
        self.assertIn("BILL-004", bill_numbers)
    
    def test_get_sales_by_date_range(self):
        """Test retrieving sales within a date range"""
        # Create sales with different dates
        now = datetime.now()
        
        sale1 = Sale(
            bill_number="BILL-005",
            cashier_id=self.cashier.user_id,
            subtotal=Decimal("10.00"),
            tax_amount=Decimal("1.00"),
            total=Decimal("11.00"),
            items=[
                SaleItem(
                    product_id=self.product1.product_id,
                    product_name=self.product1.name,
                    quantity=1,
                    unit_price=Decimal("10.00"),
                    line_total=Decimal("10.00")
                )
            ],
            sale_date=datetime(2024, 1, 1, 10, 0, 0)
        )
        
        sale2 = Sale(
            bill_number="BILL-006",
            cashier_id=self.cashier.user_id,
            subtotal=Decimal("20.00"),
            tax_amount=Decimal("2.00"),
            total=Decimal("22.00"),
            items=[
                SaleItem(
                    product_id=self.product2.product_id,
                    product_name=self.product2.name,
                    quantity=1,
                    unit_price=Decimal("20.00"),
                    line_total=Decimal("20.00")
                )
            ],
            sale_date=datetime(2024, 1, 15, 14, 0, 0)
        )
        
        sale3 = Sale(
            bill_number="BILL-007",
            cashier_id=self.cashier.user_id,
            subtotal=Decimal("30.00"),
            tax_amount=Decimal("3.00"),
            total=Decimal("33.00"),
            items=[
                SaleItem(
                    product_id=self.product1.product_id,
                    product_name=self.product1.name,
                    quantity=3,
                    unit_price=Decimal("10.00"),
                    line_total=Decimal("30.00")
                )
            ],
            sale_date=datetime(2024, 2, 1, 9, 0, 0)
        )
        
        self.repository.create(sale1)
        self.repository.create(sale2)
        self.repository.create(sale3)
        
        # Query for January 2024
        start_date = datetime(2024, 1, 1, 0, 0, 0)
        end_date = datetime(2024, 1, 31, 23, 59, 59)
        
        results = self.repository.get_by_date_range(start_date, end_date)
        
        self.assertEqual(len(results), 2)
        bill_numbers = [s.bill_number for s in results]
        self.assertIn("BILL-005", bill_numbers)
        self.assertIn("BILL-006", bill_numbers)
        self.assertNotIn("BILL-007", bill_numbers)
    
    def test_get_sales_by_date_range_empty(self):
        """Test date range query with no results"""
        start_date = datetime(2020, 1, 1, 0, 0, 0)
        end_date = datetime(2020, 12, 31, 23, 59, 59)
        
        results = self.repository.get_by_date_range(start_date, end_date)
        
        self.assertEqual(len(results), 0)


if __name__ == '__main__':
    unittest.main()
