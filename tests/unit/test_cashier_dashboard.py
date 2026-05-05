"""Unit tests for cashier dashboard functionality."""
import unittest
import os
import tempfile
from decimal import Decimal

from src.database.database_manager import DatabaseManager
from src.database.product_repository import ProductRepository
from src.database.sale_repository import SaleRepository
from src.database.user_repository import UserRepository
from src.services.product_service import ProductService
from src.services.inventory_service import InventoryService
from src.services.sales_service import SalesService
from src.services.authentication_service import AuthenticationService
from src.models.product import Product
from src.models.user import User
from src.config import Config


class TestCashierDashboardIntegration(unittest.TestCase):
    """Test cashier dashboard integration with services."""
    
    def setUp(self):
        """Set up test database and services."""
        # Create temporary database
        self.db_fd, self.db_path = tempfile.mkstemp()
        self.db_manager = DatabaseManager(self.db_path)
        self.db_manager.initialize_database()
        
        # Create repositories
        self.product_repo = ProductRepository(self.db_manager)
        self.sale_repo = SaleRepository(self.db_manager)
        self.user_repo = UserRepository(self.db_manager)
        
        # Create services
        self.product_service = ProductService(self.product_repo)
        self.inventory_service = InventoryService(self.product_repo)
        self.sales_service = SalesService(
            self.product_repo,
            self.sale_repo,
            self.inventory_service
        )
        self.auth_service = AuthenticationService(self.user_repo)
        
        # Create test user (cashier)
        self.cashier = User(
            username="test_cashier",
            password_hash=self.auth_service.hash_password("password123"),
            role="cashier"
        )
        self.cashier = self.user_repo.create(self.cashier)
        
        # Create test products
        self.product1 = Product(
            name="Test Product 1",
            price=Decimal("10.00"),
            quantity=50,
            category="Test"
        )
        self.product1 = self.product_repo.create(self.product1)
        
        self.product2 = Product(
            name="Test Product 2",
            price=Decimal("5.50"),
            quantity=30,
            category="Test"
        )
        self.product2 = self.product_repo.create(self.product2)
    
    def tearDown(self):
        """Clean up test database."""
        # Close database connection first
        self.db_manager.close_connection()
        os.close(self.db_fd)
        try:
            os.unlink(self.db_path)
        except PermissionError:
            # On Windows, file may still be locked
            pass
    
    def test_product_search(self):
        """Test product search functionality."""
        # Search for products
        results = self.product_service.search_products("Test Product")
        
        self.assertEqual(len(results), 2)
        self.assertIn(self.product1.name, [p.name for p in results])
        self.assertIn(self.product2.name, [p.name for p in results])
    
    def test_add_to_cart_workflow(self):
        """Test adding products to cart."""
        # Create cart
        cart = self.sales_service.create_cart()
        self.assertTrue(cart.is_empty())
        
        # Add product to cart
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        
        self.assertFalse(cart.is_empty())
        self.assertEqual(len(cart.items), 1)
        self.assertEqual(cart.items[0].quantity, 2)
        self.assertEqual(cart.items[0].product_name, "Test Product 1")
    
    def test_cart_totals_calculation(self):
        """Test cart totals calculation."""
        # Create cart and add products
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        cart = self.sales_service.add_to_cart(cart, self.product2.product_id, 3)
        
        # Calculate totals
        totals = self.sales_service.calculate_totals(cart)
        
        # Expected: (10.00 * 2) + (5.50 * 3) = 20.00 + 16.50 = 36.50
        expected_subtotal = Decimal("36.50")
        expected_tax = Decimal("3.65")  # 10% of 36.50
        expected_total = Decimal("40.15")
        
        self.assertEqual(totals['subtotal'], expected_subtotal)
        self.assertEqual(totals['tax_amount'], expected_tax)
        self.assertEqual(totals['total'], expected_total)
    
    def test_remove_from_cart(self):
        """Test removing items from cart."""
        # Create cart and add products
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        cart = self.sales_service.add_to_cart(cart, self.product2.product_id, 3)
        
        self.assertEqual(len(cart.items), 2)
        
        # Remove one product
        cart = self.sales_service.remove_from_cart(cart, self.product1.product_id)
        
        self.assertEqual(len(cart.items), 1)
        self.assertEqual(cart.items[0].product_id, self.product2.product_id)
    
    def test_update_cart_quantity(self):
        """Test updating item quantity in cart."""
        # Create cart and add product
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        
        self.assertEqual(cart.items[0].quantity, 2)
        
        # Update quantity
        cart = self.sales_service.update_cart_item(cart, self.product1.product_id, 5)
        
        self.assertEqual(cart.items[0].quantity, 5)
    
    def test_complete_sale_workflow(self):
        """Test complete sale process."""
        # Create cart and add products
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        cart = self.sales_service.add_to_cart(cart, self.product2.product_id, 1)
        
        # Get initial stock levels
        initial_stock1 = self.product_repo.get_by_id(self.product1.product_id).quantity
        initial_stock2 = self.product_repo.get_by_id(self.product2.product_id).quantity
        
        # Process sale
        sale = self.sales_service.process_sale(cart, self.cashier)
        
        # Verify sale was created
        self.assertIsNotNone(sale.sale_id)
        self.assertIsNotNone(sale.bill_number)
        self.assertEqual(len(sale.items), 2)
        
        # Verify inventory was updated
        updated_stock1 = self.product_repo.get_by_id(self.product1.product_id).quantity
        updated_stock2 = self.product_repo.get_by_id(self.product2.product_id).quantity
        
        self.assertEqual(updated_stock1, initial_stock1 - 2)
        self.assertEqual(updated_stock2, initial_stock2 - 1)
    
    def test_bill_generation(self):
        """Test bill generation."""
        # Create and process sale
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 1)
        sale = self.sales_service.process_sale(cart, self.cashier)
        
        # Generate bill
        bill = self.sales_service.generate_bill(sale)
        
        # Verify bill contains required information
        self.assertIn(sale.bill_number, bill)
        self.assertIn("Test Product 1", bill)
        self.assertIn("10.00", bill)
        self.assertIn("Subtotal", bill)
        self.assertIn("Tax", bill)
        self.assertIn("TOTAL", bill)
    
    def test_stock_validation(self):
        """Test stock validation when adding to cart."""
        # Create cart
        cart = self.sales_service.create_cart()
        
        # Try to add more than available stock
        with self.assertRaises(Exception) as context:
            cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 100)
        
        self.assertIn("Insufficient stock", str(context.exception))


if __name__ == '__main__':
    unittest.main()
