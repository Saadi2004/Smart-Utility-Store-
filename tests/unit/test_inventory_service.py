"""Unit tests for InventoryService"""
import unittest
from decimal import Decimal
from datetime import datetime
from src.services.inventory_service import InventoryService
from src.database.product_repository import ProductRepository
from src.database.database_manager import DatabaseManager
from src.models.product import Product
from src.exceptions import ValidationError, BusinessLogicError


class TestInventoryService(unittest.TestCase):
    """Test cases for InventoryService"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.db_manager = DatabaseManager(":memory:")
        self.db_manager.initialize_database()
        self.product_repository = ProductRepository(self.db_manager)
        self.inventory_service = InventoryService(self.product_repository)
        
        # Create test products
        self.product1 = Product(
            name="Test Product 1",
            price=Decimal("10.99"),
            quantity=50,
            category="Electronics"
        )
        self.product1 = self.product_repository.create(self.product1)
        
        self.product2 = Product(
            name="Test Product 2",
            price=Decimal("5.99"),
            quantity=5,
            category="Books"
        )
        self.product2 = self.product_repository.create(self.product2)
        
        self.product3 = Product(
            name="Out of Stock Product",
            price=Decimal("15.99"),
            quantity=0,
            category="Toys"
        )
        self.product3 = self.product_repository.create(self.product3)
    
    def test_get_stock_level_success(self):
        """Test retrieving stock level for existing product"""
        stock_level = self.inventory_service.get_stock_level(self.product1.product_id)
        self.assertEqual(stock_level, 50)
    
    def test_get_stock_level_invalid_id(self):
        """Test get_stock_level with invalid product ID"""
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.get_stock_level(-1)
        self.assertEqual(context.exception.field, "product_id")
    
    def test_get_stock_level_nonexistent_product(self):
        """Test get_stock_level for non-existent product"""
        with self.assertRaises(BusinessLogicError):
            self.inventory_service.get_stock_level(9999)
    
    def test_update_stock_increase(self):
        """Test increasing stock quantity"""
        result = self.inventory_service.update_stock(self.product1.product_id, 10)
        self.assertTrue(result)
        
        updated_stock = self.inventory_service.get_stock_level(self.product1.product_id)
        self.assertEqual(updated_stock, 60)
    
    def test_update_stock_decrease(self):
        """Test decreasing stock quantity"""
        result = self.inventory_service.update_stock(self.product1.product_id, -20)
        self.assertTrue(result)
        
        updated_stock = self.inventory_service.get_stock_level(self.product1.product_id)
        self.assertEqual(updated_stock, 30)
    
    def test_update_stock_to_zero(self):
        """Test decreasing stock to exactly zero"""
        result = self.inventory_service.update_stock(self.product1.product_id, -50)
        self.assertTrue(result)
        
        updated_stock = self.inventory_service.get_stock_level(self.product1.product_id)
        self.assertEqual(updated_stock, 0)
    
    def test_update_stock_negative_result(self):
        """Test that update_stock rejects changes that would result in negative quantity"""
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.update_stock(self.product1.product_id, -100)
        self.assertEqual(context.exception.field, "quantity_change")
        self.assertIn("Insufficient stock", context.exception.message)
    
    def test_update_stock_invalid_id(self):
        """Test update_stock with invalid product ID"""
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.update_stock(0, 10)
        self.assertEqual(context.exception.field, "product_id")
    
    def test_update_stock_nonexistent_product(self):
        """Test update_stock for non-existent product"""
        with self.assertRaises(BusinessLogicError):
            self.inventory_service.update_stock(9999, 10)
    
    def test_check_availability_sufficient_stock(self):
        """Test check_availability when sufficient stock is available"""
        result = self.inventory_service.check_availability(self.product1.product_id, 30)
        self.assertTrue(result)
    
    def test_check_availability_exact_stock(self):
        """Test check_availability when requested quantity equals available stock"""
        result = self.inventory_service.check_availability(self.product1.product_id, 50)
        self.assertTrue(result)
    
    def test_check_availability_insufficient_stock(self):
        """Test check_availability when insufficient stock is available"""
        result = self.inventory_service.check_availability(self.product1.product_id, 100)
        self.assertFalse(result)
    
    def test_check_availability_out_of_stock(self):
        """Test check_availability for out of stock product"""
        result = self.inventory_service.check_availability(self.product3.product_id, 1)
        self.assertFalse(result)
    
    def test_check_availability_invalid_product_id(self):
        """Test check_availability with invalid product ID"""
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.check_availability(-1, 10)
        self.assertEqual(context.exception.field, "product_id")
    
    def test_check_availability_invalid_quantity(self):
        """Test check_availability with invalid requested quantity"""
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.check_availability(self.product1.product_id, 0)
        self.assertEqual(context.exception.field, "requested_quantity")
        
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.check_availability(self.product1.product_id, -5)
        self.assertEqual(context.exception.field, "requested_quantity")
    
    def test_check_availability_nonexistent_product(self):
        """Test check_availability for non-existent product"""
        with self.assertRaises(BusinessLogicError):
            self.inventory_service.check_availability(9999, 10)
    
    def test_get_low_stock_products_default_threshold(self):
        """Test get_low_stock_products with default threshold"""
        low_stock = self.inventory_service.get_low_stock_products()
        
        # Should include product2 (quantity=5) and product3 (quantity=0)
        self.assertEqual(len(low_stock), 2)
        product_ids = [p.product_id for p in low_stock]
        self.assertIn(self.product2.product_id, product_ids)
        self.assertIn(self.product3.product_id, product_ids)
        self.assertNotIn(self.product1.product_id, product_ids)
    
    def test_get_low_stock_products_custom_threshold(self):
        """Test get_low_stock_products with custom threshold"""
        low_stock = self.inventory_service.get_low_stock_products(threshold=5)
        
        # Should include product2 (quantity=5) and product3 (quantity=0)
        self.assertEqual(len(low_stock), 2)
        
        low_stock = self.inventory_service.get_low_stock_products(threshold=4)
        
        # Should only include product3 (quantity=0)
        self.assertEqual(len(low_stock), 1)
        self.assertEqual(low_stock[0].product_id, self.product3.product_id)
    
    def test_get_low_stock_products_high_threshold(self):
        """Test get_low_stock_products with high threshold"""
        low_stock = self.inventory_service.get_low_stock_products(threshold=100)
        
        # Should include all products
        self.assertEqual(len(low_stock), 3)
    
    def test_get_low_stock_products_zero_threshold(self):
        """Test get_low_stock_products with zero threshold"""
        low_stock = self.inventory_service.get_low_stock_products(threshold=0)
        
        # Should only include product3 (quantity=0)
        self.assertEqual(len(low_stock), 1)
        self.assertEqual(low_stock[0].product_id, self.product3.product_id)
    
    def test_get_low_stock_products_invalid_threshold(self):
        """Test get_low_stock_products with invalid threshold"""
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.get_low_stock_products(threshold=-1)
        self.assertEqual(context.exception.field, "threshold")
    
    def test_adjust_inventory_increase(self):
        """Test manually adjusting inventory to a higher quantity"""
        result = self.inventory_service.adjust_inventory(
            self.product1.product_id,
            100,
            "Received new shipment"
        )
        self.assertTrue(result)
        
        updated_stock = self.inventory_service.get_stock_level(self.product1.product_id)
        self.assertEqual(updated_stock, 100)
    
    def test_adjust_inventory_decrease(self):
        """Test manually adjusting inventory to a lower quantity"""
        result = self.inventory_service.adjust_inventory(
            self.product1.product_id,
            20,
            "Damaged goods removed"
        )
        self.assertTrue(result)
        
        updated_stock = self.inventory_service.get_stock_level(self.product1.product_id)
        self.assertEqual(updated_stock, 20)
    
    def test_adjust_inventory_to_zero(self):
        """Test manually adjusting inventory to zero"""
        result = self.inventory_service.adjust_inventory(
            self.product1.product_id,
            0,
            "Discontinued product"
        )
        self.assertTrue(result)
        
        updated_stock = self.inventory_service.get_stock_level(self.product1.product_id)
        self.assertEqual(updated_stock, 0)
    
    def test_adjust_inventory_invalid_product_id(self):
        """Test adjust_inventory with invalid product ID"""
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.adjust_inventory(0, 50, "Test reason")
        self.assertEqual(context.exception.field, "product_id")
    
    def test_adjust_inventory_negative_quantity(self):
        """Test adjust_inventory with negative quantity"""
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.adjust_inventory(self.product1.product_id, -10, "Test reason")
        self.assertEqual(context.exception.field, "new_quantity")
    
    def test_adjust_inventory_empty_reason(self):
        """Test adjust_inventory with empty reason"""
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.adjust_inventory(self.product1.product_id, 50, "")
        self.assertEqual(context.exception.field, "reason")
        
        with self.assertRaises(ValidationError) as context:
            self.inventory_service.adjust_inventory(self.product1.product_id, 50, "   ")
        self.assertEqual(context.exception.field, "reason")
    
    def test_adjust_inventory_nonexistent_product(self):
        """Test adjust_inventory for non-existent product"""
        with self.assertRaises(BusinessLogicError):
            self.inventory_service.adjust_inventory(9999, 50, "Test reason")


if __name__ == '__main__':
    unittest.main()
