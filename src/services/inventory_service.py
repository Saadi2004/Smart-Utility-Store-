"""Inventory management service"""
from typing import List, Optional
from src.models.product import Product
from src.database.product_repository import ProductRepository
from src.exceptions import ValidationError, BusinessLogicError


class InventoryService:
    """Service for inventory management operations"""
    
    def __init__(self, product_repository: ProductRepository):
        """
        Initialize the InventoryService.
        
        Args:
            product_repository: ProductRepository instance for database operations
        """
        self.product_repository = product_repository
    
    def get_stock_level(self, product_id: int) -> int:
        """
        Retrieve current stock quantity for a product.
        
        Args:
            product_id: ID of the product
        
        Returns:
            Current stock quantity
        
        Raises:
            ValidationError: If product_id is invalid
            BusinessLogicError: If product does not exist
        """
        if product_id is None or product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise BusinessLogicError(f"Product with ID {product_id} does not exist")
        
        return product.quantity
    
    def update_stock(self, product_id: int, quantity_change: int) -> bool:
        """
        Adjust product quantity by a specified amount (positive or negative).
        
        Args:
            product_id: ID of the product
            quantity_change: Amount to add (positive) or subtract (negative)
        
        Returns:
            True if update successful
        
        Raises:
            ValidationError: If product_id is invalid or resulting quantity would be negative
            BusinessLogicError: If product does not exist
        """
        if product_id is None or product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise BusinessLogicError(f"Product with ID {product_id} does not exist")
        
        new_quantity = product.quantity + quantity_change
        
        if new_quantity < 0:
            raise ValidationError(
                "quantity_change",
                f"Insufficient stock. Current: {product.quantity}, Requested change: {quantity_change}"
            )
        
        product.quantity = new_quantity
        self.product_repository.update(product)
        
        return True
    
    def check_availability(self, product_id: int, requested_quantity: int) -> bool:
        """
        Verify if sufficient stock is available for a sale.
        
        Args:
            product_id: ID of the product
            requested_quantity: Quantity requested for sale
        
        Returns:
            True if sufficient stock available, False otherwise
        
        Raises:
            ValidationError: If product_id or requested_quantity is invalid
            BusinessLogicError: If product does not exist
        """
        if product_id is None or product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        if requested_quantity is None or requested_quantity <= 0:
            raise ValidationError("requested_quantity", "Requested quantity must be a positive integer")
        
        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise BusinessLogicError(f"Product with ID {product_id} does not exist")
        
        return product.quantity >= requested_quantity
    
    def get_low_stock_products(self, threshold: int = 10) -> List[Product]:
        """
        Get products with stock levels at or below the threshold.
        
        Args:
            threshold: Stock level threshold (default: 10)
        
        Returns:
            List of products with low stock
        
        Raises:
            ValidationError: If threshold is invalid
        """
        if threshold is None or threshold < 0:
            raise ValidationError("threshold", "Threshold must be a non-negative integer")
        
        all_products = self.product_repository.get_all()
        
        return [product for product in all_products if product.quantity <= threshold]
    
    def adjust_inventory(self, product_id: int, new_quantity: int, reason: str) -> bool:
        """
        Manually adjust inventory to a specific quantity with a reason.
        
        Args:
            product_id: ID of the product
            new_quantity: New quantity to set
            reason: Reason for the adjustment (for audit purposes)
        
        Returns:
            True if adjustment successful
        
        Raises:
            ValidationError: If product_id, new_quantity, or reason is invalid
            BusinessLogicError: If product does not exist
        """
        if product_id is None or product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        if new_quantity is None or new_quantity < 0:
            raise ValidationError("new_quantity", "New quantity must be a non-negative integer")
        
        if not reason or not reason.strip():
            raise ValidationError("reason", "Reason for adjustment cannot be empty")
        
        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise BusinessLogicError(f"Product with ID {product_id} does not exist")
        
        product.quantity = new_quantity
        self.product_repository.update(product)
        
        return True
