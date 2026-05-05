"""Product repository for database operations"""
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from src.models.product import Product
from src.database.database_manager import DatabaseManager
from src.exceptions import DatabaseError


class ProductRepository:
    """Repository for Product CRUD and search operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize the ProductRepository.
        
        Args:
            db_manager: DatabaseManager instance for database operations
        """
        self.db_manager = db_manager
    
    def create(self, product: Product) -> Product:
        """
        Create a new product in the database.
        
        Args:
            product: Product object to create
        
        Returns:
            Product: Created product with assigned product_id
        
        Raises:
            DatabaseError: If creation fails
        """
        try:
            product.validate()
            
            query = """
                INSERT INTO products (name, price, cost_price, quantity, category, description, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            params = (
                product.name,
                float(product.price),
                float(product.cost_price) if product.cost_price is not None else 0.0,
                product.quantity,
                product.category,
                product.description,
                product.created_at.isoformat(),
                product.updated_at.isoformat()
            )
            
            product_id = self.db_manager.execute_command(query, params)
            product.product_id = product_id
            
            return product
        except Exception as e:
            raise DatabaseError(f"Failed to create product: {str(e)}", e)
    
    def get_by_id(self, product_id: int) -> Optional[Product]:
        """
        Retrieve a product by ID.
        
        Args:
            product_id: ID of the product to retrieve
        
        Returns:
            Product if found, None otherwise
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = "SELECT * FROM products WHERE product_id = ?"
            results = self.db_manager.execute_query(query, (product_id,))
            
            if not results:
                return None
            
            return self._row_to_product(results[0])
        except Exception as e:
            raise DatabaseError(f"Failed to get product by ID: {str(e)}", e)
    
    def get_all(self) -> List[Product]:
        """
        Retrieve all products.
        
        Returns:
            List of all products
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = "SELECT * FROM products ORDER BY name"
            results = self.db_manager.execute_query(query)
            
            return [self._row_to_product(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to get all products: {str(e)}", e)
    
    def search(self, query: str) -> List[Product]:
        """
        Search for products by name or category.
        
        Args:
            query: Search query string
        
        Returns:
            List of matching products
        
        Raises:
            DatabaseError: If search fails
        """
        try:
            search_pattern = f"%{query}%"
            sql = """
                SELECT * FROM products
                WHERE name LIKE ? OR category LIKE ?
                ORDER BY name
            """
            results = self.db_manager.execute_query(sql, (search_pattern, search_pattern))
            
            return [self._row_to_product(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to search products: {str(e)}", e)
    
    def update(self, product: Product) -> Product:
        """
        Update an existing product.
        
        Args:
            product: Product object with updated data
        
        Returns:
            Updated product
        
        Raises:
            DatabaseError: If update fails
        """
        try:
            product.validate()
            
            # Update the updated_at timestamp
            product.updated_at = datetime.now()
            
            query = """
                UPDATE products
                SET name = ?, price = ?, cost_price = ?, quantity = ?, category = ?, description = ?, updated_at = ?
                WHERE product_id = ?
            """
            params = (
                product.name,
                float(product.price),
                float(product.cost_price) if product.cost_price is not None else 0.0,
                product.quantity,
                product.category,
                product.description,
                product.updated_at.isoformat(),
                product.product_id
            )
            
            rows_affected = self.db_manager.execute_command(query, params)
            
            if rows_affected == 0:
                raise DatabaseError(f"Product with ID {product.product_id} not found", None)
            
            return product
        except Exception as e:
            raise DatabaseError(f"Failed to update product: {str(e)}", e)
    
    def delete(self, product_id: int) -> bool:
        """
        Delete a product by ID.
        
        Args:
            product_id: ID of the product to delete
        
        Returns:
            True if deleted, False if not found
        
        Raises:
            DatabaseError: If deletion fails
        """
        try:
            query = "DELETE FROM products WHERE product_id = ?"
            rows_affected = self.db_manager.execute_command(query, (product_id,))
            
            return rows_affected > 0
        except Exception as e:
            raise DatabaseError(f"Failed to delete product: {str(e)}", e)
    
    def _row_to_product(self, row: dict) -> Product:
        """
        Convert a database row to a Product object.
        
        Args:
            row: Dictionary representing a database row
        
        Returns:
            Product object
        """
        return Product(
            product_id=row['product_id'],
            name=row['name'],
            price=Decimal(str(row['price'])),
            cost_price=Decimal(str(row.get('cost_price', 0))) if row.get('cost_price') is not None else None,
            quantity=row['quantity'],
            category=row['category'],
            description=row.get('description', ''),
            created_at=datetime.fromisoformat(row['created_at']),
            updated_at=datetime.fromisoformat(row['updated_at'])
        )
