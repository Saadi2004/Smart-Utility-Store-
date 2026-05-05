"""Unit tests for SalesService"""
import unittest
from decimal import Decimal
from datetime import datetime
from src.services.sales_service import SalesService
from src.services.inventory_service import InventoryService
from src.database.product_repository import ProductRepository
from src.database.sale_repository import SaleRepository
from src.database.user_repository import UserRepository
from src.database.database_manager import DatabaseManager
from src.models.product import Product
from src.models.user import User
from src.models.cart import Cart
from src.exceptions import ValidationError, BusinessLogicError


class TestSalesService(unittest.TestCase):
    """Test cases for SalesService"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.db_manager = DatabaseManager(":memory:")
        self.db_manager.initialize_database()
        
        self.product_repository = ProductRepository(self.db_manager)
        self.sale_repository = SaleRepository(self.db_manager)
        self.user_repository = UserRepository(self.db_manager)
        self.inventory_service = InventoryService(self.product_repository)
        
        self.sales_service = SalesService(
            self.product_repository,
            self.sale_repository,
            self.inventory_service
        )
        
        # Create test products
        self.product1 = Product(
            name="Laptop",
            price=Decimal("999.99"),
            quantity=10,
            category="Electronics"
        )
        self.product1 = self.product_repository.create(self.product1)
        
        self.product2 = Product(
            name="Mouse",
            price=Decimal("25.50"),
            quantity=50,
            category="Electronics"
        )
        self.product2 = self.product_repository.create(self.product2)
        
        self.product3 = Product(
            name="Out of Stock Item",
            price=Decimal("10.00"),
            quantity=0,
            category="Test"
        )
        self.product3 = self.product_repository.create(self.product3)
        
        # Create test cashier
        self.cashier = User(
            username="cashier1",
            password_hash="hashed_password",
            role="cashier"
        )
        self.cashier = self.user_repository.create(self.cashier)
    
    def test_create_cart(self):
        """Test creating a new cart"""
        cart = self.sales_service.create_cart()
        
        self.assertIsNotNone(cart)
        self.assertIsInstance(cart, Cart)
        self.assertTrue(cart.is_empty())
        self.assertIsNotNone(cart.cart_id)
    
    def test_add_to_cart_success(self):
        """Test adding a product to cart successfully"""
        cart = self.sales_service.create_cart()
        
        updated_cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        
        self.assertEqual(len(updated_cart.items), 1)
        self.assertEqual(updated_cart.items[0].product_id, self.product1.product_id)
        self.assertEqual(updated_cart.items[0].quantity, 2)
        self.assertEqual(updated_cart.items[0].unit_price, self.product1.price)
    
    def test_add_to_cart_multiple_products(self):
        """Test adding multiple different products to cart"""
        cart = self.sales_service.create_cart()
        
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 1)
        cart = self.sales_service.add_to_cart(cart, self.product2.product_id, 3)
        
        self.assertEqual(len(cart.items), 2)
    
    def test_add_to_cart_same_product_twice(self):
        """Test adding the same product twice increases quantity"""
        cart = self.sales_service.create_cart()
        
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 3)
        
        self.assertEqual(len(cart.items), 1)
        self.assertEqual(cart.items[0].quantity, 5)
    
    def test_add_to_cart_insufficient_stock(self):
        """Test adding product with insufficient stock raises error"""
        cart = self.sales_service.create_cart()
        
        with self.assertRaises(BusinessLogicError) as context:
            self.sales_service.add_to_cart(cart, self.product1.product_id, 20)
        
        self.assertIn("Insufficient stock", str(context.exception))
    
    def test_add_to_cart_out_of_stock(self):
        """Test adding out of stock product raises error"""
        cart = self.sales_service.create_cart()
        
        with self.assertRaises(BusinessLogicError) as context:
            self.sales_service.add_to_cart(cart, self.product3.product_id, 1)
        
        self.assertIn("Insufficient stock", str(context.exception))

    def test_add_to_cart_invalid_product_id(self):
        """Test adding product with invalid ID raises error"""
        cart = self.sales_service.create_cart()
        
        with self.assertRaises(ValidationError) as context:
            self.sales_service.add_to_cart(cart, -1, 1)
        self.assertEqual(context.exception.field, "product_id")
        
        with self.assertRaises(ValidationError) as context:
            self.sales_service.add_to_cart(cart, 0, 1)
        self.assertEqual(context.exception.field, "product_id")
    
    def test_add_to_cart_invalid_quantity(self):
        """Test adding product with invalid quantity raises error"""
        cart = self.sales_service.create_cart()
        
        with self.assertRaises(ValidationError) as context:
            self.sales_service.add_to_cart(cart, self.product1.product_id, 0)
        self.assertEqual(context.exception.field, "quantity")
        
        with self.assertRaises(ValidationError) as context:
            self.sales_service.add_to_cart(cart, self.product1.product_id, -5)
        self.assertEqual(context.exception.field, "quantity")
    
    def test_add_to_cart_nonexistent_product(self):
        """Test adding non-existent product raises error"""
        cart = self.sales_service.create_cart()
        
        with self.assertRaises(BusinessLogicError) as context:
            self.sales_service.add_to_cart(cart, 9999, 1)
        
        self.assertIn("does not exist", str(context.exception))
    
    def test_add_to_cart_none_cart(self):
        """Test adding to None cart raises error"""
        with self.assertRaises(ValidationError) as context:
            self.sales_service.add_to_cart(None, self.product1.product_id, 1)
        self.assertEqual(context.exception.field, "cart")
    
    def test_remove_from_cart_success(self):
        """Test removing a product from cart successfully"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        cart = self.sales_service.add_to_cart(cart, self.product2.product_id, 1)
        
        self.assertEqual(len(cart.items), 2)
        
        updated_cart = self.sales_service.remove_from_cart(cart, self.product1.product_id)
        
        self.assertEqual(len(updated_cart.items), 1)
        self.assertEqual(updated_cart.items[0].product_id, self.product2.product_id)
    
    def test_remove_from_cart_product_not_in_cart(self):
        """Test removing product not in cart raises error"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 1)
        
        with self.assertRaises(BusinessLogicError) as context:
            self.sales_service.remove_from_cart(cart, self.product2.product_id)
        
        self.assertIn("not found in cart", str(context.exception))
    
    def test_remove_from_cart_invalid_product_id(self):
        """Test removing with invalid product ID raises error"""
        cart = self.sales_service.create_cart()
        
        with self.assertRaises(ValidationError) as context:
            self.sales_service.remove_from_cart(cart, -1)
        self.assertEqual(context.exception.field, "product_id")
    
    def test_remove_from_cart_none_cart(self):
        """Test removing from None cart raises error"""
        with self.assertRaises(ValidationError) as context:
            self.sales_service.remove_from_cart(None, self.product1.product_id)
        self.assertEqual(context.exception.field, "cart")
    
    def test_update_cart_item_success(self):
        """Test updating cart item quantity successfully"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        
        updated_cart = self.sales_service.update_cart_item(cart, self.product1.product_id, 5)
        
        self.assertEqual(updated_cart.items[0].quantity, 5)
    
    def test_update_cart_item_decrease_quantity(self):
        """Test decreasing cart item quantity"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 5)
        
        updated_cart = self.sales_service.update_cart_item(cart, self.product1.product_id, 2)
        
        self.assertEqual(updated_cart.items[0].quantity, 2)
    
    def test_update_cart_item_insufficient_stock(self):
        """Test updating to quantity exceeding stock raises error"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        
        with self.assertRaises(BusinessLogicError) as context:
            self.sales_service.update_cart_item(cart, self.product1.product_id, 20)
        
        self.assertIn("Insufficient stock", str(context.exception))
    
    def test_update_cart_item_product_not_in_cart(self):
        """Test updating product not in cart raises error"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 1)
        
        with self.assertRaises(BusinessLogicError) as context:
            self.sales_service.update_cart_item(cart, self.product2.product_id, 5)
        
        self.assertIn("not found in cart", str(context.exception))
    
    def test_update_cart_item_invalid_quantity(self):
        """Test updating with invalid quantity raises error"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        
        with self.assertRaises(ValidationError) as context:
            self.sales_service.update_cart_item(cart, self.product1.product_id, 0)
        self.assertEqual(context.exception.field, "quantity")
        
        with self.assertRaises(ValidationError) as context:
            self.sales_service.update_cart_item(cart, self.product1.product_id, -3)
        self.assertEqual(context.exception.field, "quantity")
    
    def test_calculate_totals_empty_cart(self):
        """Test calculating totals for empty cart"""
        cart = self.sales_service.create_cart()
        
        totals = self.sales_service.calculate_totals(cart)
        
        self.assertEqual(totals['subtotal'], Decimal("0"))
        self.assertEqual(totals['tax_amount'], Decimal("0.00"))
        self.assertEqual(totals['total'], Decimal("0.00"))
    
    def test_calculate_totals_single_item(self):
        """Test calculating totals for cart with single item"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 1)
        
        totals = self.sales_service.calculate_totals(cart)
        
        expected_subtotal = Decimal("999.99")
        expected_tax = (expected_subtotal * Decimal("0.10")).quantize(Decimal("0.01"))
        expected_total = expected_subtotal + expected_tax
        
        self.assertEqual(totals['subtotal'], expected_subtotal)
        self.assertEqual(totals['tax_amount'], expected_tax)
        self.assertEqual(totals['total'], expected_total)
    
    def test_calculate_totals_multiple_items(self):
        """Test calculating totals for cart with multiple items"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        cart = self.sales_service.add_to_cart(cart, self.product2.product_id, 3)
        
        totals = self.sales_service.calculate_totals(cart)
        
        # 2 * 999.99 + 3 * 25.50 = 1999.98 + 76.50 = 2076.48
        expected_subtotal = Decimal("2076.48")
        expected_tax = (expected_subtotal * Decimal("0.10")).quantize(Decimal("0.01"))
        expected_total = expected_subtotal + expected_tax
        
        self.assertEqual(totals['subtotal'], expected_subtotal)
        self.assertEqual(totals['tax_amount'], expected_tax)
        self.assertEqual(totals['total'], expected_total)
    
    def test_calculate_totals_none_cart(self):
        """Test calculating totals for None cart raises error"""
        with self.assertRaises(ValidationError) as context:
            self.sales_service.calculate_totals(None)
        self.assertEqual(context.exception.field, "cart")

    def test_process_sale_success(self):
        """Test processing a sale successfully"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        cart = self.sales_service.add_to_cart(cart, self.product2.product_id, 3)
        
        initial_stock1 = self.product1.quantity
        initial_stock2 = self.product2.quantity
        
        sale = self.sales_service.process_sale(cart, self.cashier)
        
        # Verify sale object
        self.assertIsNotNone(sale)
        self.assertIsNotNone(sale.sale_id)
        self.assertIsNotNone(sale.bill_number)
        self.assertTrue(sale.bill_number.startswith("BILL-"))
        self.assertEqual(sale.cashier_id, self.cashier.user_id)
        self.assertEqual(len(sale.items), 2)
        
        # Verify totals
        expected_subtotal = Decimal("2076.48")
        self.assertEqual(sale.subtotal, expected_subtotal)
        
        # Verify inventory was updated
        updated_stock1 = self.inventory_service.get_stock_level(self.product1.product_id)
        updated_stock2 = self.inventory_service.get_stock_level(self.product2.product_id)
        
        self.assertEqual(updated_stock1, initial_stock1 - 2)
        self.assertEqual(updated_stock2, initial_stock2 - 3)
    
    def test_process_sale_empty_cart(self):
        """Test processing sale with empty cart raises error"""
        cart = self.sales_service.create_cart()
        
        with self.assertRaises(BusinessLogicError) as context:
            self.sales_service.process_sale(cart, self.cashier)
        
        self.assertIn("empty cart", str(context.exception))
    
    def test_process_sale_none_cart(self):
        """Test processing sale with None cart raises error"""
        with self.assertRaises(ValidationError) as context:
            self.sales_service.process_sale(None, self.cashier)
        self.assertEqual(context.exception.field, "cart")
    
    def test_process_sale_none_cashier(self):
        """Test processing sale with None cashier raises error"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 1)
        
        with self.assertRaises(ValidationError) as context:
            self.sales_service.process_sale(cart, None)
        self.assertEqual(context.exception.field, "cashier")
    
    def test_process_sale_sequential_bill_numbers(self):
        """Test that sequential sales get sequential bill numbers"""
        cart1 = self.sales_service.create_cart()
        cart1 = self.sales_service.add_to_cart(cart1, self.product1.product_id, 1)
        
        cart2 = self.sales_service.create_cart()
        cart2 = self.sales_service.add_to_cart(cart2, self.product2.product_id, 1)
        
        sale1 = self.sales_service.process_sale(cart1, self.cashier)
        sale2 = self.sales_service.process_sale(cart2, self.cashier)
        
        # Extract bill numbers
        bill_num1 = int(sale1.bill_number.split('-')[-1])
        bill_num2 = int(sale2.bill_number.split('-')[-1])
        
        self.assertEqual(bill_num2, bill_num1 + 1)
    
    def test_process_sale_persists_to_database(self):
        """Test that processed sale is persisted to database"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 1)
        
        sale = self.sales_service.process_sale(cart, self.cashier)
        
        # Retrieve from database
        retrieved_sale = self.sale_repository.get_by_id(sale.sale_id)
        
        self.assertIsNotNone(retrieved_sale)
        self.assertEqual(retrieved_sale.bill_number, sale.bill_number)
        self.assertEqual(retrieved_sale.total, sale.total)
        self.assertEqual(len(retrieved_sale.items), len(sale.items))
    
    def test_generate_bill_success(self):
        """Test generating a formatted bill"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 2)
        cart = self.sales_service.add_to_cart(cart, self.product2.product_id, 1)
        
        sale = self.sales_service.process_sale(cart, self.cashier)
        bill = self.sales_service.generate_bill(sale)
        
        # Verify bill contains required information
        self.assertIsInstance(bill, str)
        self.assertIn("SMART UTILITY STORE", bill)
        self.assertIn(sale.bill_number, bill)
        self.assertIn("Laptop", bill)
        self.assertIn("Mouse", bill)
        self.assertIn("Subtotal:", bill)
        self.assertIn("Tax", bill)
        self.assertIn("TOTAL:", bill)
        self.assertIn("Thank you", bill)
    
    def test_generate_bill_none_sale(self):
        """Test generating bill with None sale raises error"""
        with self.assertRaises(ValidationError) as context:
            self.sales_service.generate_bill(None)
        self.assertEqual(context.exception.field, "sale")
    
    def test_generate_bill_formatting(self):
        """Test bill formatting includes correct values"""
        cart = self.sales_service.create_cart()
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 1)
        
        sale = self.sales_service.process_sale(cart, self.cashier)
        bill = self.sales_service.generate_bill(sale)
        
        # Check that numeric values are present in the bill (with flexible formatting)
        self.assertIn(str(sale.subtotal), bill)
        self.assertIn(str(sale.tax_amount), bill)
        self.assertIn(str(sale.total), bill)
    
    def test_complete_sales_workflow(self):
        """Test complete sales workflow from cart to bill"""
        # Create cart
        cart = self.sales_service.create_cart()
        self.assertTrue(cart.is_empty())
        
        # Add items
        cart = self.sales_service.add_to_cart(cart, self.product1.product_id, 1)
        cart = self.sales_service.add_to_cart(cart, self.product2.product_id, 2)
        self.assertEqual(len(cart.items), 2)
        
        # Calculate totals
        totals = self.sales_service.calculate_totals(cart)
        self.assertGreater(totals['total'], Decimal("0"))
        
        # Update item quantity
        cart = self.sales_service.update_cart_item(cart, self.product2.product_id, 3)
        self.assertEqual(cart.items[1].quantity, 3)
        
        # Process sale
        initial_stock = self.inventory_service.get_stock_level(self.product1.product_id)
        sale = self.sales_service.process_sale(cart, self.cashier)
        self.assertIsNotNone(sale.sale_id)
        
        # Verify inventory updated
        final_stock = self.inventory_service.get_stock_level(self.product1.product_id)
        self.assertEqual(final_stock, initial_stock - 1)
        
        # Generate bill
        bill = self.sales_service.generate_bill(sale)
        self.assertIn(sale.bill_number, bill)


if __name__ == '__main__':
    unittest.main()
