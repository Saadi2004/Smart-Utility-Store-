"""Unit tests for data models"""
import unittest
from datetime import datetime
from decimal import Decimal
from src.models import User, Product, Cart, CartItem, Sale, SaleItem
from src.exceptions import ValidationError


class TestUser(unittest.TestCase):
    """Test User model"""
    
    def test_user_creation(self):
        """Test creating a valid user"""
        user = User(
            username="testuser",
            password_hash="hashed_password",
            role="admin"
        )
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.role, "admin")
        self.assertIsNone(user.user_id)
    
    def test_user_validation_success(self):
        """Test user validation with valid data"""
        user = User(
            username="testuser",
            password_hash="hashed_password",
            role="cashier"
        )
        user.validate()  # Should not raise
    
    def test_user_validation_empty_username(self):
        """Test user validation fails with empty username"""
        user = User(username="", password_hash="hash", role="admin")
        with self.assertRaises(ValidationError) as context:
            user.validate()
        self.assertEqual(context.exception.field, "username")
    
    def test_user_validation_short_username(self):
        """Test user validation fails with short username"""
        user = User(username="ab", password_hash="hash", role="admin")
        with self.assertRaises(ValidationError) as context:
            user.validate()
        self.assertEqual(context.exception.field, "username")
    
    def test_user_validation_invalid_role(self):
        """Test user validation fails with invalid role"""
        user = User(username="testuser", password_hash="hash", role="invalid")
        with self.assertRaises(ValidationError) as context:
            user.validate()
        self.assertEqual(context.exception.field, "role")
    
    def test_user_equality(self):
        """Test user equality comparison"""
        user1 = User(user_id=1, username="test", password_hash="hash", role="admin")
        user2 = User(user_id=1, username="test", password_hash="hash", role="admin")
        user3 = User(user_id=2, username="test", password_hash="hash", role="admin")
        
        self.assertEqual(user1, user2)
        self.assertNotEqual(user1, user3)


class TestProduct(unittest.TestCase):
    """Test Product model"""
    
    def test_product_creation(self):
        """Test creating a valid product"""
        product = Product(
            name="Test Product",
            price=Decimal("10.99"),
            quantity=50,
            category="Electronics"
        )
        self.assertEqual(product.name, "Test Product")
        self.assertEqual(product.price, Decimal("10.99"))
        self.assertEqual(product.quantity, 50)
    
    def test_product_validation_success(self):
        """Test product validation with valid data"""
        product = Product(
            name="Valid Product",
            price=Decimal("5.00"),
            quantity=10,
            category="Food"
        )
        product.validate()  # Should not raise
    
    def test_product_validation_empty_name(self):
        """Test product validation fails with empty name"""
        product = Product(name="", price=Decimal("10"), quantity=5, category="Test")
        with self.assertRaises(ValidationError) as context:
            product.validate()
        self.assertEqual(context.exception.field, "name")
    
    def test_product_validation_negative_price(self):
        """Test product validation fails with negative price"""
        product = Product(name="Test", price=Decimal("-5"), quantity=5, category="Test")
        with self.assertRaises(ValidationError) as context:
            product.validate()
        self.assertEqual(context.exception.field, "price")
    
    def test_product_validation_zero_price(self):
        """Test product validation fails with zero price"""
        product = Product(name="Test", price=Decimal("0"), quantity=5, category="Test")
        with self.assertRaises(ValidationError) as context:
            product.validate()
        self.assertEqual(context.exception.field, "price")
    
    def test_product_validation_negative_quantity(self):
        """Test product validation fails with negative quantity"""
        product = Product(name="Test", price=Decimal("10"), quantity=-1, category="Test")
        with self.assertRaises(ValidationError) as context:
            product.validate()
        self.assertEqual(context.exception.field, "quantity")
    
    def test_product_out_of_stock(self):
        """Test out of stock detection"""
        product = Product(name="Test", price=Decimal("10"), quantity=0, category="Test")
        self.assertTrue(product.is_out_of_stock())
        
        product.quantity = 1
        self.assertFalse(product.is_out_of_stock())
    
    def test_product_equality(self):
        """Test product equality comparison"""
        product1 = Product(product_id=1, name="Test", price=Decimal("10"), quantity=5, category="Cat")
        product2 = Product(product_id=1, name="Test", price=Decimal("10"), quantity=5, category="Cat")
        product3 = Product(product_id=2, name="Test", price=Decimal("10"), quantity=5, category="Cat")
        
        self.assertEqual(product1, product2)
        self.assertNotEqual(product1, product3)


class TestCartItem(unittest.TestCase):
    """Test CartItem model"""
    
    def test_cart_item_creation(self):
        """Test creating a valid cart item"""
        item = CartItem(
            product_id=1,
            product_name="Test Product",
            unit_price=Decimal("10.00"),
            quantity=2
        )
        self.assertEqual(item.product_id, 1)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.line_total, Decimal("20.00"))
    
    def test_cart_item_line_total_calculation(self):
        """Test line total calculation"""
        item = CartItem(
            product_id=1,
            product_name="Test",
            unit_price=Decimal("5.50"),
            quantity=3
        )
        self.assertEqual(item.line_total, Decimal("16.50"))
    
    def test_cart_item_validation_success(self):
        """Test cart item validation with valid data"""
        item = CartItem(
            product_id=1,
            product_name="Test",
            unit_price=Decimal("10"),
            quantity=1
        )
        item.validate()  # Should not raise
    
    def test_cart_item_validation_invalid_quantity(self):
        """Test cart item validation fails with zero quantity"""
        item = CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=0)
        with self.assertRaises(ValidationError) as context:
            item.validate()
        self.assertEqual(context.exception.field, "quantity")
    
    def test_cart_item_equality(self):
        """Test cart item equality comparison"""
        item1 = CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=2)
        item2 = CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=2)
        item3 = CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=3)
        
        self.assertEqual(item1, item2)
        self.assertNotEqual(item1, item3)


class TestCart(unittest.TestCase):
    """Test Cart model"""
    
    def test_cart_creation(self):
        """Test creating an empty cart"""
        cart = Cart()
        self.assertIsNotNone(cart.cart_id)
        self.assertEqual(len(cart.items), 0)
        self.assertTrue(cart.is_empty())
    
    def test_cart_add_item(self):
        """Test adding item to cart"""
        cart = Cart()
        item = CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=2)
        cart.add_item(item)
        
        self.assertEqual(len(cart.items), 1)
        self.assertFalse(cart.is_empty())
    
    def test_cart_add_duplicate_item_increases_quantity(self):
        """Test adding same product increases quantity"""
        cart = Cart()
        item1 = CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=2)
        item2 = CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=3)
        
        cart.add_item(item1)
        cart.add_item(item2)
        
        self.assertEqual(len(cart.items), 1)
        self.assertEqual(cart.items[0].quantity, 5)
    
    def test_cart_remove_item(self):
        """Test removing item from cart"""
        cart = Cart()
        item = CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=2)
        cart.add_item(item)
        
        result = cart.remove_item(1)
        self.assertTrue(result)
        self.assertTrue(cart.is_empty())
    
    def test_cart_remove_nonexistent_item(self):
        """Test removing item that doesn't exist"""
        cart = Cart()
        result = cart.remove_item(999)
        self.assertFalse(result)
    
    def test_cart_update_item_quantity(self):
        """Test updating item quantity"""
        cart = Cart()
        item = CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=2)
        cart.add_item(item)
        
        result = cart.update_item_quantity(1, 5)
        self.assertTrue(result)
        self.assertEqual(cart.items[0].quantity, 5)
    
    def test_cart_clear(self):
        """Test clearing cart"""
        cart = Cart()
        cart.add_item(CartItem(product_id=1, product_name="Test", unit_price=Decimal("10"), quantity=2))
        cart.add_item(CartItem(product_id=2, product_name="Test2", unit_price=Decimal("5"), quantity=1))
        
        cart.clear()
        self.assertTrue(cart.is_empty())
    
    def test_cart_subtotal_calculation(self):
        """Test cart subtotal calculation"""
        cart = Cart()
        cart.add_item(CartItem(product_id=1, product_name="Test1", unit_price=Decimal("10.00"), quantity=2))
        cart.add_item(CartItem(product_id=2, product_name="Test2", unit_price=Decimal("5.50"), quantity=3))
        
        expected_subtotal = Decimal("20.00") + Decimal("16.50")
        self.assertEqual(cart.subtotal, expected_subtotal)
    
    def test_cart_tax_calculation(self):
        """Test cart tax calculation"""
        cart = Cart()
        cart.add_item(CartItem(product_id=1, product_name="Test", unit_price=Decimal("100.00"), quantity=1))
        
        expected_tax = Decimal("10.00")  # 10% of 100
        self.assertEqual(cart.tax_amount, expected_tax)
    
    def test_cart_total_calculation(self):
        """Test cart total calculation"""
        cart = Cart()
        cart.add_item(CartItem(product_id=1, product_name="Test", unit_price=Decimal("100.00"), quantity=1))
        
        expected_total = Decimal("110.00")  # 100 + 10% tax
        self.assertEqual(cart.total, expected_total)


class TestSaleItem(unittest.TestCase):
    """Test SaleItem model"""
    
    def test_sale_item_creation(self):
        """Test creating a valid sale item"""
        item = SaleItem(
            product_id=1,
            product_name="Test Product",
            quantity=2,
            unit_price=Decimal("10.00"),
            line_total=Decimal("20.00")
        )
        self.assertEqual(item.product_id, 1)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.line_total, Decimal("20.00"))
    
    def test_sale_item_validation_success(self):
        """Test sale item validation with valid data"""
        item = SaleItem(
            product_id=1,
            product_name="Test",
            quantity=2,
            unit_price=Decimal("10"),
            line_total=Decimal("20")
        )
        item.validate()  # Should not raise
    
    def test_sale_item_validation_incorrect_line_total(self):
        """Test sale item validation fails with incorrect line total"""
        item = SaleItem(
            product_id=1,
            product_name="Test",
            quantity=2,
            unit_price=Decimal("10"),
            line_total=Decimal("15")  # Should be 20
        )
        with self.assertRaises(ValidationError) as context:
            item.validate()
        self.assertEqual(context.exception.field, "line_total")


class TestSale(unittest.TestCase):
    """Test Sale model"""
    
    def test_sale_creation(self):
        """Test creating a valid sale"""
        items = [
            SaleItem(
                product_id=1,
                product_name="Test",
                quantity=2,
                unit_price=Decimal("10.00"),
                line_total=Decimal("20.00")
            )
        ]
        sale = Sale(
            bill_number="BILL-001",
            cashier_id=1,
            subtotal=Decimal("20.00"),
            tax_amount=Decimal("2.00"),
            total=Decimal("22.00"),
            items=items
        )
        self.assertEqual(sale.bill_number, "BILL-001")
        self.assertEqual(len(sale.items), 1)
        self.assertEqual(sale.total, Decimal("22.00"))
    
    def test_sale_validation_success(self):
        """Test sale validation with valid data"""
        items = [
            SaleItem(
                product_id=1,
                product_name="Test",
                quantity=2,
                unit_price=Decimal("10.00"),
                line_total=Decimal("20.00")
            )
        ]
        sale = Sale(
            bill_number="BILL-001",
            cashier_id=1,
            subtotal=Decimal("20.00"),
            tax_amount=Decimal("2.00"),
            total=Decimal("22.00"),
            items=items
        )
        sale.validate()  # Should not raise
    
    def test_sale_validation_empty_items(self):
        """Test sale validation fails with no items"""
        sale = Sale(
            bill_number="BILL-001",
            cashier_id=1,
            subtotal=Decimal("0"),
            tax_amount=Decimal("0"),
            total=Decimal("0"),
            items=[]
        )
        with self.assertRaises(ValidationError) as context:
            sale.validate()
        self.assertEqual(context.exception.field, "items")
    
    def test_sale_validation_incorrect_subtotal(self):
        """Test sale validation fails with incorrect subtotal"""
        items = [
            SaleItem(
                product_id=1,
                product_name="Test",
                quantity=2,
                unit_price=Decimal("10.00"),
                line_total=Decimal("20.00")
            )
        ]
        sale = Sale(
            bill_number="BILL-001",
            cashier_id=1,
            subtotal=Decimal("15.00"),  # Should be 20.00
            tax_amount=Decimal("2.00"),
            total=Decimal("17.00"),
            items=items
        )
        with self.assertRaises(ValidationError) as context:
            sale.validate()
        self.assertEqual(context.exception.field, "subtotal")
    
    def test_sale_validation_incorrect_total(self):
        """Test sale validation fails with incorrect total"""
        items = [
            SaleItem(
                product_id=1,
                product_name="Test",
                quantity=2,
                unit_price=Decimal("10.00"),
                line_total=Decimal("20.00")
            )
        ]
        sale = Sale(
            bill_number="BILL-001",
            cashier_id=1,
            subtotal=Decimal("20.00"),
            tax_amount=Decimal("2.00"),
            total=Decimal("25.00"),  # Should be 22.00
            items=items
        )
        with self.assertRaises(ValidationError) as context:
            sale.validate()
        self.assertEqual(context.exception.field, "total")


if __name__ == '__main__':
    unittest.main()
