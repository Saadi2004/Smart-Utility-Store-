"""Product data model"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from src.exceptions import ValidationError


class Product:
    """Represents a product in the inventory"""
    
    def __init__(
        self,
        name: str,
        price: Decimal,
        quantity: int,
        category: str,
        product_id: Optional[int] = None,
        cost_price: Optional[Decimal] = None,
        description: str = "",
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.product_id = product_id
        self.name = name
        self.price = price if isinstance(price, Decimal) else Decimal(str(price))
        self.cost_price = cost_price if cost_price is None or isinstance(cost_price, Decimal) else Decimal(str(cost_price))
        self.quantity = quantity
        self.category = category
        self.description = description
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
    
    def get_profit_margin(self) -> Decimal:
        """Calculate profit margin percentage."""
        if self.cost_price is None or self.cost_price == 0 or self.price == 0:
            return Decimal("0")
        return ((self.price - self.cost_price) / self.price) * 100
    
    def get_profit_per_unit(self) -> Decimal:
        """Calculate profit per unit."""
        if self.cost_price is None:
            return Decimal("0")
        return self.price - self.cost_price
    
    def validate(self) -> None:
        """Validate product data"""
        if not self.name or not self.name.strip():
            raise ValidationError("name", "Product name cannot be empty")
        
        if len(self.name) > 100:
            raise ValidationError("name", "Product name cannot exceed 100 characters")
        
        if self.price <= 0:
            raise ValidationError("price", "Sale price must be greater than zero")
        
        if self.cost_price is not None and self.cost_price < 0:
            raise ValidationError("cost_price", "Cost price cannot be negative")
        
        if self.cost_price is not None and self.cost_price > self.price:
            raise ValidationError("cost_price", "Cost price cannot be greater than sale price")
        
        if self.quantity < 0:
            raise ValidationError("quantity", "Quantity cannot be negative")
        
        if not self.category or not self.category.strip():
            raise ValidationError("category", "Category cannot be empty")
        
        if len(self.category) > 50:
            raise ValidationError("category", "Category cannot exceed 50 characters")
    
    def is_out_of_stock(self) -> bool:
        """Check if product is out of stock"""
        return self.quantity == 0
    
    def __eq__(self, other) -> bool:
        """Compare products for equality"""
        if not isinstance(other, Product):
            return False
        return (
            self.product_id == other.product_id and
            self.name == other.name and
            self.price == other.price and
            self.cost_price == other.cost_price and
            self.quantity == other.quantity and
            self.category == other.category and
            self.description == other.description
        )
    
    def __repr__(self) -> str:
        return f"Product(id={self.product_id}, name='{self.name}', cost=${self.cost_price}, price=${self.price}, quantity={self.quantity})"
