"""Cart data models"""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import uuid4
from src.exceptions import ValidationError


class CartItem:
    """Represents an item in the shopping cart"""
    
    def __init__(
        self,
        product_id: int,
        product_name: str,
        unit_price: Decimal,
        quantity: int
    ):
        self.product_id = product_id
        self.product_name = product_name
        self.unit_price = unit_price if isinstance(unit_price, Decimal) else Decimal(str(unit_price))
        self.quantity = quantity
    
    @property
    def line_total(self) -> Decimal:
        """Calculate line total (quantity * unit_price)"""
        return self.unit_price * self.quantity
    
    def validate(self) -> None:
        """Validate cart item data"""
        if self.product_id is None or self.product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        if not self.product_name or not self.product_name.strip():
            raise ValidationError("product_name", "Product name cannot be empty")
        
        if self.unit_price <= 0:
            raise ValidationError("unit_price", "Unit price must be greater than zero")
        
        if self.quantity <= 0:
            raise ValidationError("quantity", "Quantity must be greater than zero")
    
    def __eq__(self, other) -> bool:
        """Compare cart items for equality"""
        if not isinstance(other, CartItem):
            return False
        return (
            self.product_id == other.product_id and
            self.product_name == other.product_name and
            self.unit_price == other.unit_price and
            self.quantity == other.quantity
        )
    
    def __repr__(self) -> str:
        return f"CartItem(product_id={self.product_id}, name='{self.product_name}', qty={self.quantity}, total={self.line_total})"


class Cart:
    """Represents a shopping cart for a sale transaction"""
    
    TAX_RATE = Decimal("0.00")  # 0% tax rate
    
    def __init__(
        self,
        cart_id: Optional[str] = None,
        items: Optional[List[CartItem]] = None,
        created_at: Optional[datetime] = None
    ):
        self.cart_id = cart_id or str(uuid4())
        self.items = items or []
        self.created_at = created_at or datetime.now()
    
    def add_item(self, item: CartItem) -> None:
        """Add an item to the cart or update quantity if already exists"""
        item.validate()
        
        # Check if product already in cart
        for existing_item in self.items:
            if existing_item.product_id == item.product_id:
                existing_item.quantity += item.quantity
                return
        
        # Add new item
        self.items.append(item)
    
    def remove_item(self, product_id: int) -> bool:
        """Remove an item from the cart"""
        for i, item in enumerate(self.items):
            if item.product_id == product_id:
                self.items.pop(i)
                return True
        return False
    
    def update_item_quantity(self, product_id: int, quantity: int) -> bool:
        """Update the quantity of an item in the cart"""
        if quantity <= 0:
            raise ValidationError("quantity", "Quantity must be greater than zero")
        
        for item in self.items:
            if item.product_id == product_id:
                item.quantity = quantity
                return True
        return False
    
    def clear(self) -> None:
        """Clear all items from the cart"""
        self.items = []
    
    @property
    def subtotal(self) -> Decimal:
        """Calculate cart subtotal (sum of all line totals)"""
        return sum(item.line_total for item in self.items)
    
    @property
    def tax_amount(self) -> Decimal:
        """Calculate tax amount"""
        return (self.subtotal * self.TAX_RATE).quantize(Decimal("0.01"))
    
    @property
    def total(self) -> Decimal:
        """Calculate cart total (subtotal + tax)"""
        return self.subtotal + self.tax_amount
    
    def is_empty(self) -> bool:
        """Check if cart is empty"""
        return len(self.items) == 0
    
    def validate(self) -> None:
        """Validate cart data"""
        if not self.cart_id:
            raise ValidationError("cart_id", "Cart ID cannot be empty")
        
        for item in self.items:
            item.validate()
    
    def __eq__(self, other) -> bool:
        """Compare carts for equality"""
        if not isinstance(other, Cart):
            return False
        return (
            self.cart_id == other.cart_id and
            self.items == other.items
        )
    
    def __repr__(self) -> str:
        return f"Cart(id='{self.cart_id}', items={len(self.items)}, total={self.total})"
