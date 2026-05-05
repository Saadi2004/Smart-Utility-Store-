# Design Document: Smart Utility Store & Billing Management System

## Overview

The Smart Utility Store & Billing Management System is a desktop POS application built with a layered architecture to ensure separation of concerns, maintainability, and offline operation. The system uses SQLite for local data persistence and follows a Model-View-Controller (MVC) pattern to separate business logic from presentation.

The application will be built using Python with Tkinter for the GUI (easily convertible to EXE using PyInstaller) and SQLite3 for database management. This technology stack provides:
- Native desktop application feel
- Simple deployment as standalone executable
- Reliable offline operation
- Cross-platform compatibility (with focus on Windows)
- Minimal dependencies

## Architecture

### High-Level Architecture

```mermaid
graph TB
    UI[Presentation Layer - Tkinter GUI]
    BL[Business Logic Layer]
    DAL[Data Access Layer]
    DB[(SQLite Database)]
    
    UI --> BL
    BL --> DAL
    DAL --> DB
    
    subgraph "User Interface"
        UI
    end
    
    subgraph "Application Core"
        BL
        DAL
    end
    
    subgraph "Data Storage"
        DB
    end
```

### Layered Architecture

1. **Presentation Layer (UI)**
   - Tkinter-based graphical user interface
   - Separate views for Admin and Cashier roles
   - Forms for product management, sales processing, and reporting
   - Responsive event-driven interface

2. **Business Logic Layer**
   - Authentication and authorization services
   - Product management services
   - Sales processing services
   - Inventory management services
   - Bill generation services
   - Report generation services
   - Input validation and business rules enforcement

3. **Data Access Layer**
   - Database connection management
   - CRUD operations for all entities
   - Transaction management
   - Query builders and data mappers
   - Database initialization and migration

4. **Data Storage Layer**
   - SQLite database file
   - Schema definitions
   - Indexes for performance
   - Data integrity constraints

## Components and Interfaces

### 1. Authentication Module

**Responsibilities:**
- User login and logout
- Session management
- Password hashing and verification
- Role-based access control

**Key Classes:**

```python
class AuthenticationService:
    def login(username: str, password: str) -> Session
    def logout(session: Session) -> bool
    def verify_password(plain_password: str, hashed_password: str) -> bool
    def hash_password(password: str) -> str
    def get_current_user(session: Session) -> User

class Session:
    session_id: str
    user: User
    login_time: datetime
    is_active: bool
```

### 2. Product Management Module

**Responsibilities:**
- CRUD operations for products
- Product search and filtering
- Product validation

**Key Classes:**

```python
class ProductService:
    def create_product(product: Product) -> Product
    def get_product(product_id: int) -> Product
    def update_product(product: Product) -> Product
    def delete_product(product_id: int) -> bool
    def list_products(filters: dict) -> list[Product]
    def search_products(query: str) -> list[Product]
    def validate_product(product: Product) -> ValidationResult

class Product:
    product_id: int
    name: str
    price: Decimal
    quantity: int
    category: str
    created_at: datetime
    updated_at: datetime
```

### 3. Inventory Management Module

**Responsibilities:**
- Track stock levels
- Update quantities on sales
- Provide low stock alerts
- Manual inventory adjustments

**Key Classes:**

```python
class InventoryService:
    def get_stock_level(product_id: int) -> int
    def update_stock(product_id: int, quantity_change: int) -> bool
    def check_availability(product_id: int, requested_quantity: int) -> bool
    def get_low_stock_products(threshold: int) -> list[Product]
    def adjust_inventory(product_id: int, new_quantity: int, reason: str) -> bool
```

### 4. Sales Processing Module

**Responsibilities:**
- Manage shopping cart
- Calculate totals and taxes
- Process sales transactions
- Generate bills

**Key Classes:**

```python
class SalesService:
    def create_cart() -> Cart
    def add_to_cart(cart: Cart, product_id: int, quantity: int) -> Cart
    def remove_from_cart(cart: Cart, product_id: int) -> Cart
    def update_cart_item(cart: Cart, product_id: int, quantity: int) -> Cart
    def calculate_totals(cart: Cart) -> CartTotals
    def process_sale(cart: Cart, cashier: User) -> Sale
    def generate_bill(sale: Sale) -> Bill

class Cart:
    cart_id: str
    items: list[CartItem]
    created_at: datetime

class CartItem:
    product: Product
    quantity: int
    line_total: Decimal

class CartTotals:
    subtotal: Decimal
    tax_amount: Decimal
    total: Decimal

class Sale:
    sale_id: int
    bill_number: str
    cashier: User
    items: list[SaleItem]
    subtotal: Decimal
    tax_amount: Decimal
    total: Decimal
    sale_date: datetime

class Bill:
    bill_number: str
    sale: Sale
    formatted_content: str
```

### 5. Reporting Module

**Responsibilities:**
- Generate sales reports
- Calculate revenue summaries
- Filter transactions by date range
- Display transaction history

**Key Classes:**

```python
class ReportingService:
    def get_sales_summary(start_date: datetime, end_date: datetime) -> SalesSummary
    def get_transaction_history(filters: dict) -> list[Sale]
    def get_transaction_details(sale_id: int) -> Sale
    def generate_daily_report(date: datetime) -> DailyReport
    def generate_period_report(start_date: datetime, end_date: datetime) -> PeriodReport

class SalesSummary:
    total_sales: Decimal
    transaction_count: int
    average_transaction: Decimal
    period_start: datetime
    period_end: datetime

class DailyReport:
    date: datetime
    total_revenue: Decimal
    transaction_count: int
    top_products: list[tuple[Product, int]]
```

### 6. Data Access Layer

**Responsibilities:**
- Database connection management
- Execute queries and commands
- Map database rows to objects
- Handle transactions

**Key Classes:**

```python
class DatabaseManager:
    def get_connection() -> Connection
    def initialize_database() -> bool
    def execute_query(query: str, params: tuple) -> list[dict]
    def execute_command(command: str, params: tuple) -> int
    def begin_transaction() -> Transaction
    def commit_transaction(transaction: Transaction) -> bool
    def rollback_transaction(transaction: Transaction) -> bool

class UserRepository:
    def create(user: User) -> User
    def get_by_id(user_id: int) -> User
    def get_by_username(username: str) -> User
    def update(user: User) -> User
    def delete(user_id: int) -> bool

class ProductRepository:
    def create(product: Product) -> Product
    def get_by_id(product_id: int) -> Product
    def get_all() -> list[Product]
    def search(query: str) -> list[Product]
    def update(product: Product) -> Product
    def delete(product_id: int) -> bool

class SaleRepository:
    def create(sale: Sale) -> Sale
    def get_by_id(sale_id: int) -> Sale
    def get_by_date_range(start: datetime, end: datetime) -> list[Sale]
    def get_all() -> list[Sale]
```

## Data Models

### Database Schema

```sql
-- Users table
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'cashier')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products table
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL CHECK(price > 0),
    quantity INTEGER NOT NULL CHECK(quantity >= 0),
    category TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sales table
CREATE TABLE sales (
    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_number TEXT UNIQUE NOT NULL,
    cashier_id INTEGER NOT NULL,
    subtotal DECIMAL(10, 2) NOT NULL,
    tax_amount DECIMAL(10, 2) NOT NULL,
    total DECIMAL(10, 2) NOT NULL,
    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cashier_id) REFERENCES users(user_id)
);

-- Sale items table
CREATE TABLE sale_items (
    sale_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    product_name TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    unit_price DECIMAL(10, 2) NOT NULL,
    line_total DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (sale_id) REFERENCES sales(sale_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Indexes for performance
CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_sales_date ON sales(sale_date);
CREATE INDEX idx_sales_cashier ON sales(cashier_id);
CREATE INDEX idx_sale_items_sale ON sale_items(sale_id);
```

### Entity Relationships

```mermaid
erDiagram
    USERS ||--o{ SALES : processes
    SALES ||--|{ SALE_ITEMS : contains
    PRODUCTS ||--o{ SALE_ITEMS : "sold in"
    
    USERS {
        int user_id PK
        string username
        string password_hash
        string role
        datetime created_at
    }
    
    PRODUCTS {
        int product_id PK
        string name
        decimal price
        int quantity
        string category
        datetime created_at
        datetime updated_at
    }
    
    SALES {
        int sale_id PK
        string bill_number
        int cashier_id FK
        decimal subtotal
        decimal tax_amount
        decimal total
        datetime sale_date
    }
    
    SALE_ITEMS {
        int sale_item_id PK
        int sale_id FK
        int product_id FK
        string product_name
        int quantity
        decimal unit_price
        decimal line_total
    }
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Authentication Success Grants Appropriate Access

*For any* valid user credentials, when authentication succeeds, the returned session should grant access only to features permitted for that user's role.

**Validates: Requirements 1.1, 1.3, 1.4**

### Property 2: Invalid Credentials Reject Login

*For any* invalid username or password combination, the authentication attempt should be rejected and no session should be created.

**Validates: Requirements 1.2**

### Property 3: Product Creation Assigns Unique Identifier

*For any* valid product data, when a product is created, the system should assign a unique product_id that does not conflict with existing products.

**Validates: Requirements 2.1**

### Property 4: Product Updates Preserve Identity

*For any* existing product, when updated with valid changes, the product_id should remain unchanged and all other specified fields should reflect the new values.

**Validates: Requirements 2.3**

### Property 5: Product Deletion Removes from Database

*For any* existing product, when deleted, subsequent queries for that product_id should return no results.

**Validates: Requirements 2.4**

### Property 6: Invalid Product Data Rejected

*For any* product data with missing required fields or invalid values (negative price, empty name), the creation or update operation should be rejected with validation errors.

**Validates: Requirements 2.5**

### Property 7: Product Search Returns Matching Results

*For any* search query, all returned products should have names or categories that match the query string.

**Validates: Requirements 2.7**

### Property 8: Sale Decrements Inventory

*For any* completed sale, the quantity of each sold product in the database should be decremented by the quantity sold.

**Validates: Requirements 3.1**

### Property 9: Inventory Reflects Current Stock

*For any* product, the quantity displayed in inventory should match the quantity stored in the database.

**Validates: Requirements 3.2**

### Property 10: Out of Stock Products Marked

*For any* product with quantity equal to zero, the system should mark it as out of stock.

**Validates: Requirements 3.3**

### Property 11: Cart Addition Respects Stock Limits

*For any* product and requested quantity, if the requested quantity exceeds available stock, the add-to-cart operation should be rejected.

**Validates: Requirements 4.3**

### Property 12: Cart Totals Calculate Correctly

*For any* cart with items, the subtotal should equal the sum of all line totals (quantity × unit price for each item).

**Validates: Requirements 4.7**

### Property 13: Cart Modifications Update Totals Immediately

*For any* cart, when an item quantity is modified or an item is removed, the recalculated totals should reflect the changes.

**Validates: Requirements 4.4, 4.5**

### Property 14: Bill Contains Complete Transaction Data

*For any* generated bill, it should include a unique bill number, timestamp, all cart items with quantities and prices, subtotal, tax amount, and total.

**Validates: Requirements 5.1**

### Property 15: Bill Numbers Are Sequential and Unique

*For any* two bills generated at different times, they should have different bill numbers, and later bills should have higher bill numbers than earlier bills.

**Validates: Requirements 5.6**

### Property 16: Sale Persistence Round Trip

*For any* completed sale, storing it to the database and then retrieving it should produce equivalent sale data (same items, quantities, prices, and totals).

**Validates: Requirements 5.2, 6.1**

### Property 17: Database Operations Maintain Data Integrity

*For any* sequence of valid database operations, the database should remain in a consistent state with all foreign key constraints satisfied.

**Validates: Requirements 6.4, 6.5**

### Property 18: Sales Report Calculations Are Accurate

*For any* date range, the sales report total revenue should equal the sum of all sale totals within that period.

**Validates: Requirements 7.1**

### Property 19: Transaction History Filtering Works Correctly

*For any* date range filter, all returned transactions should have sale dates within the specified range.

**Validates: Requirements 7.4**

### Property 20: Validation Errors Are Specific

*For any* invalid input data, the validation error message should identify which field is invalid and why.

**Validates: Requirements 10.1**

### Property 21: Numeric Inputs Must Be Positive

*For any* price or quantity input, if the value is zero or negative, the validation should reject it.

**Validates: Requirements 10.4**

### Property 22: Required Fields Must Be Present

*For any* entity creation or update, if any required field is missing or empty, the operation should be rejected with a validation error.

**Validates: Requirements 10.5**

## Error Handling

### Error Categories

1. **Validation Errors**
   - Invalid input data (negative prices, empty names)
   - Missing required fields
   - Data type mismatches
   - Response: Display specific validation messages to user

2. **Business Logic Errors**
   - Insufficient stock for sale
   - Duplicate usernames
   - Invalid credentials
   - Response: Display user-friendly error messages, maintain system state

3. **Database Errors**
   - Connection failures
   - Query execution errors
   - Constraint violations
   - Response: Log technical details, display generic error to user, attempt recovery

4. **System Errors**
   - File system access issues
   - Memory errors
   - Unexpected exceptions
   - Response: Log full stack trace, display error dialog, graceful degradation

### Error Handling Strategy

```python
class ValidationError(Exception):
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message

class BusinessLogicError(Exception):
    def __init__(self, message: str):
        self.message = message

class DatabaseError(Exception):
    def __init__(self, message: str, original_error: Exception):
        self.message = message
        self.original_error = original_error

# Error handling pattern
try:
    result = service.perform_operation(data)
except ValidationError as e:
    display_validation_error(e.field, e.message)
except BusinessLogicError as e:
    display_error_message(e.message)
except DatabaseError as e:
    log_error(e.original_error)
    display_error_message("Database operation failed. Please try again.")
except Exception as e:
    log_error(e)
    display_error_message("An unexpected error occurred.")
```

### Transaction Management

All operations that modify multiple tables should use database transactions:

```python
def process_sale(cart: Cart, cashier: User) -> Sale:
    transaction = db.begin_transaction()
    try:
        # Create sale record
        sale = sale_repository.create(sale_data)
        
        # Create sale items
        for item in cart.items:
            sale_item_repository.create(item_data)
        
        # Update inventory
        for item in cart.items:
            inventory_service.update_stock(item.product_id, -item.quantity)
        
        db.commit_transaction(transaction)
        return sale
    except Exception as e:
        db.rollback_transaction(transaction)
        raise DatabaseError("Failed to process sale", e)
```

## Testing Strategy

### Dual Testing Approach

The system will employ both unit testing and property-based testing to ensure comprehensive coverage:

- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property tests**: Verify universal properties across all inputs using randomized test data

### Unit Testing

Unit tests will focus on:
- Specific examples demonstrating correct behavior (e.g., "adding product with valid data succeeds")
- Edge cases (e.g., "product with zero quantity marked as out of stock")
- Error conditions (e.g., "invalid credentials reject login")
- Integration points between components (e.g., "sale processing updates inventory")

Framework: Python's `unittest` module

### Property-Based Testing

Property tests will focus on:
- Universal properties that hold for all inputs (e.g., "for any valid product, creation assigns unique ID")
- Comprehensive input coverage through randomization
- Invariants that must be maintained (e.g., "inventory quantity never negative")
- Round-trip properties (e.g., "save then load produces equivalent data")

Framework: `hypothesis` library for Python

**Configuration:**
- Minimum 100 iterations per property test
- Each property test must reference its design document property
- Tag format: **Feature: smart-utility-pos, Property {number}: {property_text}**

### Test Organization

```
tests/
├── unit/
│   ├── test_authentication.py
│   ├── test_product_service.py
│   ├── test_inventory_service.py
│   ├── test_sales_service.py
│   ├── test_reporting_service.py
│   └── test_repositories.py
├── property/
│   ├── test_authentication_properties.py
│   ├── test_product_properties.py
│   ├── test_inventory_properties.py
│   ├── test_sales_properties.py
│   └── test_database_properties.py
└── integration/
    ├── test_sales_flow.py
    └── test_admin_workflow.py
```

### Example Property Test

```python
from hypothesis import given, strategies as st
import unittest

class TestProductProperties(unittest.TestCase):
    # Feature: smart-utility-pos, Property 3: Product Creation Assigns Unique Identifier
    @given(
        name=st.text(min_size=1, max_size=100),
        price=st.decimals(min_value=0.01, max_value=10000, places=2),
        quantity=st.integers(min_value=0, max_value=10000),
        category=st.text(min_size=1, max_size=50)
    )
    def test_product_creation_assigns_unique_id(self, name, price, quantity, category):
        """For any valid product data, creation should assign a unique product_id"""
        product1 = self.product_service.create_product(
            Product(name=name, price=price, quantity=quantity, category=category)
        )
        product2 = self.product_service.create_product(
            Product(name=name, price=price, quantity=quantity, category=category)
        )
        
        self.assertIsNotNone(product1.product_id)
        self.assertIsNotNone(product2.product_id)
        self.assertNotEqual(product1.product_id, product2.product_id)
```

### Testing Coverage Goals

- Unit test coverage: 80% of business logic code
- Property test coverage: All 22 correctness properties implemented
- Integration test coverage: All major user workflows (login, add product, process sale, generate report)

### Continuous Testing

- Run unit tests on every code change
- Run property tests before commits
- Run full test suite including integration tests before releases
- Monitor test execution time and optimize slow tests
