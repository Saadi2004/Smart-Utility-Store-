"""
Database initialization script for Smart Utility Store & Billing Management System

Creates default users and sample products for testing on first application startup.
"""

from typing import List
from src.database.database_manager import DatabaseManager
from src.database.user_repository import UserRepository
from src.database.product_repository import ProductRepository
from src.services.authentication_service import AuthenticationService
from src.models.user import User
from src.models.product import Product
from decimal import Decimal


def check_if_initialized(db_manager: DatabaseManager) -> bool:
    """
    Check if the database has already been initialized with default data.
    
    Args:
        db_manager: DatabaseManager instance
    
    Returns:
        True if data exists, False if database is empty
    """
    try:
        # Check if any users exist
        result = db_manager.execute_query("SELECT COUNT(*) as count FROM users")
        return result[0]['count'] > 0
    except Exception:
        return False


def create_default_users(user_repository: UserRepository, auth_service: AuthenticationService) -> List[User]:
    """
    Create default admin and cashier users.
    
    Args:
        user_repository: UserRepository instance
        auth_service: AuthenticationService instance for password hashing
    
    Returns:
        List of created User objects
    """
    users = []
    
    # Create admin user
    admin_password_hash = auth_service.hash_password("admin123")
    admin = User(
        username="admin",
        password_hash=admin_password_hash,
        role="admin"
    )
    created_admin = user_repository.create(admin)
    users.append(created_admin)
    print(f"Created admin user: {created_admin.username}")
    
    # Create cashier user
    cashier_password_hash = auth_service.hash_password("cashier123")
    cashier = User(
        username="cashier",
        password_hash=cashier_password_hash,
        role="cashier"
    )
    created_cashier = user_repository.create(cashier)
    users.append(created_cashier)
    print(f"Created cashier user: {created_cashier.username}")
    
    return users


def create_sample_products(product_repository: ProductRepository) -> List[Product]:
    """
    Create sample products for testing.
    
    Args:
        product_repository: ProductRepository instance
    
    Returns:
        List of created Product objects
    """
    sample_products = [
        Product(
            name="Coca Cola 500ml",
            price=Decimal("1.50"),
            quantity=100,
            category="Beverages"
        ),
        Product(
            name="Pepsi 500ml",
            price=Decimal("1.50"),
            quantity=80,
            category="Beverages"
        ),
        Product(
            name="Mineral Water 1L",
            price=Decimal("0.75"),
            quantity=150,
            category="Beverages"
        ),
        Product(
            name="Bread Loaf",
            price=Decimal("2.50"),
            quantity=50,
            category="Bakery"
        ),
        Product(
            name="Milk 1L",
            price=Decimal("3.00"),
            quantity=60,
            category="Dairy"
        ),
        Product(
            name="Eggs (12 pack)",
            price=Decimal("4.50"),
            quantity=40,
            category="Dairy"
        ),
        Product(
            name="Rice 1kg",
            price=Decimal("5.00"),
            quantity=70,
            category="Grains"
        ),
        Product(
            name="Pasta 500g",
            price=Decimal("2.00"),
            quantity=90,
            category="Grains"
        ),
        Product(
            name="Tomato Sauce 400g",
            price=Decimal("1.75"),
            quantity=85,
            category="Canned Goods"
        ),
        Product(
            name="Olive Oil 500ml",
            price=Decimal("8.00"),
            quantity=30,
            category="Cooking"
        ),
        Product(
            name="Potato Chips 200g",
            price=Decimal("3.50"),
            quantity=120,
            category="Snacks"
        ),
        Product(
            name="Chocolate Bar 100g",
            price=Decimal("2.25"),
            quantity=110,
            category="Snacks"
        ),
        Product(
            name="Laundry Detergent 1L",
            price=Decimal("6.50"),
            quantity=45,
            category="Household"
        ),
        Product(
            name="Dish Soap 500ml",
            price=Decimal("3.25"),
            quantity=55,
            category="Household"
        ),
        Product(
            name="Toilet Paper (4 rolls)",
            price=Decimal("4.00"),
            quantity=65,
            category="Household"
        )
    ]
    
    created_products = []
    for product in sample_products:
        created = product_repository.create(product)
        created_products.append(created)
        print(f"Created product: {created.name} - ${created.price}")
    
    return created_products


def initialize_database_data(db_manager: DatabaseManager) -> bool:
    """
    Initialize the database with default users and sample products.
    
    This function should be called on first application startup.
    It checks if data already exists and only initializes if the database is empty.
    
    Args:
        db_manager: DatabaseManager instance
    
    Returns:
        True if initialization successful, False otherwise
    """
    try:
        # Check if already initialized
        if check_if_initialized(db_manager):
            print("Database already initialized with data. Skipping initialization.")
            return True
        
        print("Initializing database with default data...")
        
        # Create repositories and services
        user_repository = UserRepository(db_manager)
        product_repository = ProductRepository(db_manager)
        auth_service = AuthenticationService(user_repository)
        
        # Use transaction to ensure all-or-nothing initialization
        with db_manager.transaction():
            # Create default users
            print("\nCreating default users...")
            users = create_default_users(user_repository, auth_service)
            print(f"Created {len(users)} users")
            
            # Create sample products
            print("\nCreating sample products...")
            products = create_sample_products(product_repository)
            print(f"Created {len(products)} products")
        
        print("\nDatabase initialization completed successfully!")
        print("\nDefault credentials:")
        print("  Admin    - Username: admin    Password: admin123")
        print("  Cashier  - Username: cashier  Password: cashier123")
        
        return True
        
    except Exception as e:
        print(f"Error during database initialization: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    # For testing purposes - can be run standalone
    db_manager = DatabaseManager("pos_system.db")
    db_manager.initialize_database()
    initialize_database_data(db_manager)
    db_manager.close_connection()
