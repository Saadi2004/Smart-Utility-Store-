"""Product management service"""
from typing import Optional, List, Dict, Any
from decimal import Decimal
from src.models.product import Product
from src.database.product_repository import ProductRepository
from src.exceptions import ValidationError, BusinessLogicError


class ProductService:
    """Service for product management operations"""
    
    def __init__(self, product_repository: ProductRepository):
        """
        Initialize the ProductService.
        
        Args:
            product_repository: ProductRepository instance for database operations
        """
        self.product_repository = product_repository
    
    def create_product(self, product: Product) -> Product:
        """
        Create a new product with validation.
        
        Args:
            product: Product object to create
        
        Returns:
            Created product with assigned product_id
        
        Raises:
            ValidationError: If product data is invalid
        """
        # Validate product data
        self.validate_product(product)
        
        # Create product in database
        return self.product_repository.create(product)
    
    def get_product(self, product_id: int) -> Optional[Product]:
        """
        Retrieve a product by ID.
        
        Args:
            product_id: ID of the product to retrieve
        
        Returns:
            Product if found, None otherwise
        
        Raises:
            ValidationError: If product_id is invalid
        """
        if product_id is None or product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        return self.product_repository.get_by_id(product_id)
    
    def update_product(self, product: Product) -> Product:
        """
        Update an existing product with validation.
        
        Args:
            product: Product object with updated data
        
        Returns:
            Updated product
        
        Raises:
            ValidationError: If product data is invalid
            BusinessLogicError: If product does not exist
        """
        # Validate product ID
        if product.product_id is None or product.product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        # Check if product exists
        existing_product = self.product_repository.get_by_id(product.product_id)
        if existing_product is None:
            raise BusinessLogicError(f"Product with ID {product.product_id} does not exist")
        
        # Validate product data
        self.validate_product(product)
        
        # Update product in database
        return self.product_repository.update(product)

    def delete_product(self, product_id: int) -> bool:
        """
        Delete a product by ID.
        
        Args:
            product_id: ID of the product to delete
        
        Returns:
            True if deleted successfully, False if product not found
        
        Raises:
            ValidationError: If product_id is invalid
        """
        if product_id is None or product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        return self.product_repository.delete(product_id)
    
    def list_products(self, filters: Optional[Dict[str, Any]] = None) -> List[Product]:
        """
        List all products with optional filters.
        
        Args:
            filters: Optional dictionary of filters (e.g., {'category': 'Electronics'})
        
        Returns:
            List of products matching the filters
        """
        # Get all products
        products = self.product_repository.get_all()
        
        # Apply filters if provided
        if filters:
            if 'category' in filters:
                category = filters['category']
                products = [p for p in products if p.category.lower() == category.lower()]
            
            if 'min_price' in filters:
                min_price = Decimal(str(filters['min_price']))
                products = [p for p in products if p.price >= min_price]
            
            if 'max_price' in filters:
                max_price = Decimal(str(filters['max_price']))
                products = [p for p in products if p.price <= max_price]
            
            if 'in_stock' in filters and filters['in_stock']:
                products = [p for p in products if p.quantity > 0]
            
            if 'out_of_stock' in filters and filters['out_of_stock']:
                products = [p for p in products if p.quantity == 0]
        
        return products
    
    def search_products(self, query: str) -> List[Product]:
        """
        Search for products by name or category.
        
        Args:
            query: Search query string
        
        Returns:
            List of products matching the search query
        
        Raises:
            ValidationError: If query is empty
        """
        if not query or not query.strip():
            raise ValidationError("query", "Search query cannot be empty")
        
        return self.product_repository.search(query.strip())
    
    def validate_product(self, product: Product) -> None:
        """
        Validate product data.
        
        Args:
            product: Product object to validate
        
        Raises:
            ValidationError: If product data is invalid
        """
        # Use the Product model's built-in validation
        product.validate()
