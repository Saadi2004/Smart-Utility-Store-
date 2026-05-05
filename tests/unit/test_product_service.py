"""Unit tests for ProductService"""
import unittest
from decimal import Decimal
from src.models.product import Product
from src.services.product_service import ProductService
from src.database.product_repository import ProductRepository
from src.database.database_manager import DatabaseManager
from src.exceptions import ValidationError, BusinessLogicError


class TestProductService(unittest.TestCase):
    """Test cases for ProductService"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Use in-memory database for testing
        self.db_manager = DatabaseManager(":memory:")
        self.db_manager.initialize_database()
        self.product_repository = ProductRepository(self.db_manager)
        self.product_service = ProductService(self.product_repository)
    
    def tearDown(self):
        """Clean up after tests"""
        self.db_manager.close_connection()
    
    # Test create_product
    def test_create_product_with_valid_data(self):
        """Test creating a product with valid data"""
        product = Product(
            name="Laptop",
            price=Decimal("999.99"),
            quantity=10,
            category="Electronics"
        )
        
        created_product = self.product_service.create_product(product)
        
        self.assertIsNotNone(created_product.product_id)
        self.assertEqual(created_product.name, "Laptop")
        self.assertEqual(created_product.price, Decimal("999.99"))
        self.assertEqual(created_product.quantity, 10)
        self.assertEqual(created_product.category, "Electronics")
    
    def test_create_product_with_empty_name(self):
        """Test creating a product with empty name raises ValidationError"""
        product = Product(
            name="",
            price=Decimal("10.00"),
            quantity=5,
            category="Test"
        )
        
        with self.assertRaises(ValidationError) as context:
            self.product_service.create_product(product)
        
        self.assertEqual(context.exception.field, "name")
    
    def test_create_product_with_negative_price(self):
        """Test creating a product with negative price raises ValidationError"""
        product = Product(
            name="Test Product",
            price=Decimal("-10.00"),
            quantity=5,
            category="Test"
        )
        
        with self.assertRaises(ValidationError) as context:
            self.product_service.create_product(product)
        
        self.assertEqual(context.exception.field, "price")
    
    def test_create_product_with_negative_quantity(self):
        """Test creating a product with negative quantity raises ValidationError"""
        product = Product(
            name="Test Product",
            price=Decimal("10.00"),
            quantity=-5,
            category="Test"
        )
        
        with self.assertRaises(ValidationError) as context:
            self.product_service.create_product(product)
        
        self.assertEqual(context.exception.field, "quantity")
    
    # Test get_product
    def test_get_product_by_valid_id(self):
        """Test retrieving a product by valid ID"""
        product = Product(
            name="Mouse",
            price=Decimal("25.00"),
            quantity=50,
            category="Electronics"
        )
        created_product = self.product_service.create_product(product)
        
        retrieved_product = self.product_service.get_product(created_product.product_id)
        
        self.assertIsNotNone(retrieved_product)
        self.assertEqual(retrieved_product.product_id, created_product.product_id)
        self.assertEqual(retrieved_product.name, "Mouse")
    
    def test_get_product_with_invalid_id(self):
        """Test retrieving a product with invalid ID raises ValidationError"""
        with self.assertRaises(ValidationError) as context:
            self.product_service.get_product(-1)
        
        self.assertEqual(context.exception.field, "product_id")
    
    def test_get_product_nonexistent_id(self):
        """Test retrieving a product with nonexistent ID returns None"""
        result = self.product_service.get_product(9999)
        self.assertIsNone(result)

    # Test update_product
    def test_update_product_with_valid_data(self):
        """Test updating a product with valid data"""
        product = Product(
            name="Keyboard",
            price=Decimal("50.00"),
            quantity=20,
            category="Electronics"
        )
        created_product = self.product_service.create_product(product)
        
        # Update the product
        created_product.name = "Mechanical Keyboard"
        created_product.price = Decimal("75.00")
        
        updated_product = self.product_service.update_product(created_product)
        
        self.assertEqual(updated_product.product_id, created_product.product_id)
        self.assertEqual(updated_product.name, "Mechanical Keyboard")
        self.assertEqual(updated_product.price, Decimal("75.00"))
    
    def test_update_product_nonexistent(self):
        """Test updating a nonexistent product raises BusinessLogicError"""
        product = Product(
            name="Test",
            price=Decimal("10.00"),
            quantity=5,
            category="Test",
            product_id=9999
        )
        
        with self.assertRaises(BusinessLogicError):
            self.product_service.update_product(product)
    
    def test_update_product_with_invalid_data(self):
        """Test updating a product with invalid data raises ValidationError"""
        product = Product(
            name="Test",
            price=Decimal("10.00"),
            quantity=5,
            category="Test"
        )
        created_product = self.product_service.create_product(product)
        
        # Try to update with invalid price
        created_product.price = Decimal("-5.00")
        
        with self.assertRaises(ValidationError):
            self.product_service.update_product(created_product)
    
    # Test delete_product
    def test_delete_product_existing(self):
        """Test deleting an existing product"""
        product = Product(
            name="To Delete",
            price=Decimal("10.00"),
            quantity=5,
            category="Test"
        )
        created_product = self.product_service.create_product(product)
        
        result = self.product_service.delete_product(created_product.product_id)
        
        self.assertTrue(result)
        
        # Verify product is deleted
        retrieved = self.product_service.get_product(created_product.product_id)
        self.assertIsNone(retrieved)
    
    def test_delete_product_nonexistent(self):
        """Test deleting a nonexistent product returns False"""
        result = self.product_service.delete_product(9999)
        self.assertFalse(result)
    
    def test_delete_product_with_invalid_id(self):
        """Test deleting a product with invalid ID raises ValidationError"""
        with self.assertRaises(ValidationError):
            self.product_service.delete_product(-1)
    
    # Test list_products
    def test_list_products_all(self):
        """Test listing all products"""
        # Create multiple products
        products = [
            Product("Product 1", Decimal("10.00"), 5, "Category A"),
            Product("Product 2", Decimal("20.00"), 10, "Category B"),
            Product("Product 3", Decimal("30.00"), 0, "Category A")
        ]
        
        for product in products:
            self.product_service.create_product(product)
        
        all_products = self.product_service.list_products()
        
        self.assertEqual(len(all_products), 3)
    
    def test_list_products_with_category_filter(self):
        """Test listing products filtered by category"""
        # Create products in different categories
        self.product_service.create_product(
            Product("Product 1", Decimal("10.00"), 5, "Electronics")
        )
        self.product_service.create_product(
            Product("Product 2", Decimal("20.00"), 10, "Books")
        )
        self.product_service.create_product(
            Product("Product 3", Decimal("30.00"), 15, "Electronics")
        )
        
        filtered_products = self.product_service.list_products({'category': 'Electronics'})
        
        self.assertEqual(len(filtered_products), 2)
        for product in filtered_products:
            self.assertEqual(product.category, "Electronics")
    
    def test_list_products_with_in_stock_filter(self):
        """Test listing only in-stock products"""
        self.product_service.create_product(
            Product("In Stock", Decimal("10.00"), 5, "Test")
        )
        self.product_service.create_product(
            Product("Out of Stock", Decimal("20.00"), 0, "Test")
        )
        
        in_stock_products = self.product_service.list_products({'in_stock': True})
        
        self.assertEqual(len(in_stock_products), 1)
        self.assertEqual(in_stock_products[0].name, "In Stock")
    
    def test_list_products_with_out_of_stock_filter(self):
        """Test listing only out-of-stock products"""
        self.product_service.create_product(
            Product("In Stock", Decimal("10.00"), 5, "Test")
        )
        self.product_service.create_product(
            Product("Out of Stock", Decimal("20.00"), 0, "Test")
        )
        
        out_of_stock_products = self.product_service.list_products({'out_of_stock': True})
        
        self.assertEqual(len(out_of_stock_products), 1)
        self.assertEqual(out_of_stock_products[0].name, "Out of Stock")
    
    def test_list_products_with_price_range_filter(self):
        """Test listing products within a price range"""
        self.product_service.create_product(
            Product("Cheap", Decimal("5.00"), 10, "Test")
        )
        self.product_service.create_product(
            Product("Medium", Decimal("15.00"), 10, "Test")
        )
        self.product_service.create_product(
            Product("Expensive", Decimal("50.00"), 10, "Test")
        )
        
        filtered_products = self.product_service.list_products({
            'min_price': 10.00,
            'max_price': 30.00
        })
        
        self.assertEqual(len(filtered_products), 1)
        self.assertEqual(filtered_products[0].name, "Medium")
    
    # Test search_products
    def test_search_products_by_name(self):
        """Test searching products by name"""
        self.product_service.create_product(
            Product("Laptop Computer", Decimal("999.99"), 5, "Electronics")
        )
        self.product_service.create_product(
            Product("Desktop Computer", Decimal("799.99"), 3, "Electronics")
        )
        self.product_service.create_product(
            Product("Mouse", Decimal("25.00"), 50, "Electronics")
        )
        
        results = self.product_service.search_products("Computer")
        
        self.assertEqual(len(results), 2)
        for product in results:
            self.assertIn("Computer", product.name)
    
    def test_search_products_by_category(self):
        """Test searching products by category"""
        self.product_service.create_product(
            Product("Novel", Decimal("15.00"), 20, "Books")
        )
        self.product_service.create_product(
            Product("Textbook", Decimal("50.00"), 10, "Books")
        )
        self.product_service.create_product(
            Product("Laptop", Decimal("999.99"), 5, "Electronics")
        )
        
        results = self.product_service.search_products("Books")
        
        self.assertEqual(len(results), 2)
        for product in results:
            self.assertEqual(product.category, "Books")
    
    def test_search_products_with_empty_query(self):
        """Test searching with empty query raises ValidationError"""
        with self.assertRaises(ValidationError) as context:
            self.product_service.search_products("")
        
        self.assertEqual(context.exception.field, "query")
    
    def test_search_products_no_results(self):
        """Test searching with no matching results returns empty list"""
        self.product_service.create_product(
            Product("Product", Decimal("10.00"), 5, "Test")
        )
        
        results = self.product_service.search_products("NonexistentProduct")
        
        self.assertEqual(len(results), 0)
    
    # Test validate_product
    def test_validate_product_valid(self):
        """Test validating a valid product does not raise exception"""
        product = Product(
            name="Valid Product",
            price=Decimal("10.00"),
            quantity=5,
            category="Test"
        )
        
        # Should not raise any exception
        self.product_service.validate_product(product)
    
    def test_validate_product_invalid(self):
        """Test validating an invalid product raises ValidationError"""
        product = Product(
            name="",
            price=Decimal("10.00"),
            quantity=5,
            category="Test"
        )
        
        with self.assertRaises(ValidationError):
            self.product_service.validate_product(product)


if __name__ == '__main__':
    unittest.main()
