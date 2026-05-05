# Design Document: Customer Credit/Ledger (Due Payments)

## Overview

This design implements a comprehensive credit management system for the POS application, enabling customers to purchase items with partial or deferred payments. The system tracks customer balances, payment history, and integrates seamlessly with the existing sales workflow.

The design follows the existing architecture pattern with models, repositories, services, and UI views. It extends the current sales system with three new database tables (customers, updated sales, payment_ledger) and corresponding application layers.

## Architecture

### High-Level Components

```
┌─────────────────────────────────────────────────────────────┐
│                        UI Layer                              │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │ Cashier Dashboard│  │ Admin Dashboard  │                │
│  │  + Credit Sales  │  │  + Full Ledger   │                │
│  └────────┬─────────┘  └────────┬─────────┘                │
│           │                      │                           │
│  ┌────────┴──────────────────────┴─────────┐                │
│  │     Customer Ledger Dashboard           │                │
│  │  - Search Customers                     │                │
│  │  - View Balances                        │                │
│  │  - Receive Payments                     │                │
│  └────────┬────────────────────────────────┘                │
└───────────┼─────────────────────────────────────────────────┘
            │
┌───────────┼─────────────────────────────────────────────────┐
│           │           Service Layer                          │
│  ┌────────┴────────────┐  ┌──────────────────┐             │
│  │ CustomerService     │  │ SalesService     │             │
│  │ - Manage customers  │  │ + Credit sales   │             │
│  │ - Track balances    │  │ + Payment status │             │
│  │ - Process payments  │  └──────────────────┘             │
│  └────────┬────────────┘                                    │
└───────────┼─────────────────────────────────────────────────┘
            │
┌───────────┼─────────────────────────────────────────────────┐
│           │         Repository Layer                         │
│  ┌────────┴────────────┐  ┌──────────────────┐             │
│  │ CustomerRepository  │  │ SaleRepository   │             │
│  │ - CRUD operations   │  │ + Credit queries │             │
│  │ - Search customers  │  └──────────────────┘             │
│  │ - Payment ledger    │                                    │
│  └────────┬────────────┘                                    │
└───────────┼─────────────────────────────────────────────────┘
            │
┌───────────┴─────────────────────────────────────────────────┐
│                    Database Layer                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐              │
│  │customers │  │  sales   │  │payment_ledger│              │
│  └──────────┘  └──────────┘  └──────────────┘              │
└─────────────────────────────────────────────────────────────┘
```


## Components and Interfaces

### Database Schema

#### New Table: customers

```sql
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT DEFAULT '',
    total_balance_due DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_customers_name ON customers(name);
CREATE INDEX IF NOT EXISTS idx_customers_phone ON customers(phone);
```

#### Updated Table: sales

```sql
-- Add new columns to existing sales table
ALTER TABLE sales ADD COLUMN customer_id INTEGER DEFAULT NULL;
ALTER TABLE sales ADD COLUMN amount_paid DECIMAL(10, 2) DEFAULT NULL;
ALTER TABLE sales ADD COLUMN amount_due DECIMAL(10, 2) DEFAULT 0.00;
ALTER TABLE sales ADD COLUMN payment_status TEXT DEFAULT 'Paid' CHECK(payment_status IN ('Paid', 'Partial', 'Unpaid'));

-- Add foreign key constraint
-- Note: SQLite requires recreation of table to add FK constraint
-- Migration script will handle this properly

CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales(customer_id);
CREATE INDEX IF NOT EXISTS idx_sales_payment_status ON sales(payment_status);
```

#### New Table: payment_ledger

```sql
CREATE TABLE IF NOT EXISTS payment_ledger (
    ledger_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    sale_id INTEGER DEFAULT NULL,
    amount_paid DECIMAL(10, 2) NOT NULL CHECK(amount_paid > 0),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    received_by INTEGER NOT NULL,
    notes TEXT DEFAULT '',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (sale_id) REFERENCES sales(sale_id),
    FOREIGN KEY (received_by) REFERENCES users(user_id)
);

CREATE INDEX IF NOT EXISTS idx_ledger_customer ON payment_ledger(customer_id);
CREATE INDEX IF NOT EXISTS idx_ledger_sale ON payment_ledger(sale_id);
CREATE INDEX IF NOT EXISTS idx_ledger_date ON payment_ledger(payment_date);
```

### Data Models

#### Customer Model

```python
from datetime import datetime
from decimal import Decimal
from typing import Optional

class Customer:
    """Represents a customer who can make credit purchases"""
    
    def __init__(
        self,
        name: str,
        phone: str,
        email: str = "",
        total_balance_due: Decimal = Decimal("0.00"),
        customer_id: Optional[int] = None,
        created_date: Optional[datetime] = None,
        updated_date: Optional[datetime] = None
    ):
        self.customer_id = customer_id
        self.name = name
        self.phone = phone
        self.email = email
        self.total_balance_due = total_balance_due if isinstance(total_balance_due, Decimal) else Decimal(str(total_balance_due))
        self.created_date = created_date or datetime.now()
        self.updated_date = updated_date or datetime.now()
    
    def validate(self) -> None:
        """Validate customer data"""
        if not self.name or not self.name.strip():
            raise ValidationError("name", "Customer name cannot be empty")
        
        if not self.phone or not self.phone.strip():
            raise ValidationError("phone", "Phone number cannot be empty")
        
        if self.total_balance_due < 0:
            raise ValidationError("total_balance_due", "Balance cannot be negative")
    
    def has_outstanding_balance(self) -> bool:
        """Check if customer has any outstanding balance"""
        return self.total_balance_due > Decimal("0.00")
```


#### PaymentLedgerEntry Model

```python
from datetime import datetime
from decimal import Decimal
from typing import Optional

class PaymentLedgerEntry:
    """Represents a payment received from a customer"""
    
    def __init__(
        self,
        customer_id: int,
        amount_paid: Decimal,
        received_by: int,
        sale_id: Optional[int] = None,
        notes: str = "",
        ledger_id: Optional[int] = None,
        payment_date: Optional[datetime] = None
    ):
        self.ledger_id = ledger_id
        self.customer_id = customer_id
        self.sale_id = sale_id
        self.amount_paid = amount_paid if isinstance(amount_paid, Decimal) else Decimal(str(amount_paid))
        self.payment_date = payment_date or datetime.now()
        self.received_by = received_by
        self.notes = notes
    
    def validate(self) -> None:
        """Validate payment ledger entry"""
        if self.customer_id is None or self.customer_id <= 0:
            raise ValidationError("customer_id", "Customer ID must be a positive integer")
        
        if self.amount_paid <= 0:
            raise ValidationError("amount_paid", "Payment amount must be greater than zero")
        
        if self.received_by is None or self.received_by <= 0:
            raise ValidationError("received_by", "Cashier ID must be a positive integer")
```

#### Updated Sale Model

```python
# Add new fields to existing Sale class

class Sale:
    def __init__(
        self,
        bill_number: str,
        cashier_id: int,
        subtotal: Decimal,
        tax_amount: Decimal,
        total: Decimal,
        items: List[SaleItem],
        sale_id: Optional[int] = None,
        customer_name: str = "Walk-in Customer",
        payment_type: str = "Cash",
        sale_date: Optional[datetime] = None,
        # New fields for credit sales
        customer_id: Optional[int] = None,
        amount_paid: Optional[Decimal] = None,
        amount_due: Decimal = Decimal("0.00"),
        payment_status: str = "Paid"
    ):
        # Existing fields...
        self.customer_id = customer_id
        self.amount_paid = amount_paid if amount_paid is None or isinstance(amount_paid, Decimal) else Decimal(str(amount_paid))
        self.amount_due = amount_due if isinstance(amount_due, Decimal) else Decimal(str(amount_due))
        self.payment_status = payment_status
        
        # Auto-set amount_paid to total if not specified (backward compatibility)
        if self.amount_paid is None:
            self.amount_paid = self.total
    
    def is_credit_sale(self) -> bool:
        """Check if this is a credit sale"""
        return self.amount_due > Decimal("0.00")
    
    def is_fully_paid(self) -> bool:
        """Check if sale is fully paid"""
        return self.payment_status == "Paid"
    
    def calculate_payment_status(self) -> str:
        """Calculate payment status based on amounts"""
        if self.amount_paid >= self.total:
            return "Paid"
        elif self.amount_paid > Decimal("0.00"):
            return "Partial"
        else:
            return "Unpaid"
```


### Repository Layer

#### CustomerRepository

```python
class CustomerRepository:
    """Repository for Customer CRUD operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def create(self, customer: Customer) -> Customer:
        """Create a new customer"""
        # Insert customer and return with assigned ID
    
    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        """Retrieve customer by ID"""
    
    def get_by_phone(self, phone: str) -> Optional[Customer]:
        """Retrieve customer by exact phone match"""
    
    def search_by_name(self, name: str) -> List[Customer]:
        """Search customers by name (case-insensitive, partial match)"""
    
    def search_by_phone(self, phone: str) -> List[Customer]:
        """Search customers by phone (partial match)"""
    
    def update(self, customer: Customer) -> Customer:
        """Update customer information"""
    
    def update_balance(self, customer_id: int, amount_change: Decimal) -> None:
        """Update customer balance (add or subtract amount)"""
    
    def delete(self, customer_id: int) -> bool:
        """Delete customer (only if balance is zero)"""
    
    def get_all(self) -> List[Customer]:
        """Retrieve all customers"""
    
    def get_customers_with_balance(self) -> List[Customer]:
        """Retrieve customers with outstanding balance"""
    
    # Payment Ledger operations
    
    def add_payment(self, payment: PaymentLedgerEntry) -> PaymentLedgerEntry:
        """Record a payment in the ledger"""
    
    def get_payment_history(self, customer_id: int) -> List[PaymentLedgerEntry]:
        """Get all payments for a customer"""
    
    def get_payments_by_sale(self, sale_id: int) -> List[PaymentLedgerEntry]:
        """Get all payments linked to a specific sale"""
    
    def get_payments_by_date_range(self, start_date: datetime, end_date: datetime) -> List[PaymentLedgerEntry]:
        """Get payments within date range"""
```

#### Updated SaleRepository

```python
class SaleRepository:
    # Add new methods for credit sales
    
    def get_credit_sales_by_customer(self, customer_id: int) -> List[Sale]:
        """Get all credit sales for a customer"""
    
    def get_sales_by_payment_status(self, payment_status: str) -> List[Sale]:
        """Get sales filtered by payment status"""
    
    def update_payment_status(self, sale_id: int, payment_status: str) -> None:
        """Update payment status of a sale"""
    
    def get_outstanding_sales(self) -> List[Sale]:
        """Get all sales with outstanding balance (Partial or Unpaid)"""
```


### Service Layer

#### CustomerService

```python
class CustomerService:
    """Service for customer and credit management operations"""
    
    def __init__(
        self,
        customer_repository: CustomerRepository,
        sale_repository: SaleRepository
    ):
        self.customer_repository = customer_repository
        self.sale_repository = sale_repository
    
    # Customer Management
    
    def create_customer(self, name: str, phone: str, email: str = "") -> Customer:
        """
        Create a new customer with validation.
        
        Validates:
        - Name and phone are not empty
        - Phone number is not already registered
        
        Returns: Created customer
        Raises: ValidationError, BusinessLogicError
        """
    
    def get_customer(self, customer_id: int) -> Optional[Customer]:
        """Get customer by ID"""
    
    def search_customers(self, search_term: str) -> List[Customer]:
        """
        Search customers by name or phone.
        
        Searches both name and phone fields for matches.
        Returns combined results without duplicates.
        """
    
    def update_customer(self, customer: Customer) -> Customer:
        """Update customer information"""
    
    def delete_customer(self, customer_id: int) -> bool:
        """
        Delete customer if they have no outstanding balance.
        
        Raises: BusinessLogicError if balance > 0
        """
    
    def get_customers_with_outstanding_balance(self) -> List[Customer]:
        """Get all customers who owe money"""
    
    # Payment Processing
    
    def receive_payment(
        self,
        customer_id: int,
        amount: Decimal,
        cashier_id: int,
        sale_id: Optional[int] = None,
        notes: str = ""
    ) -> PaymentLedgerEntry:
        """
        Process a payment from customer.
        
        Operations:
        1. Validate payment amount <= customer balance
        2. Create payment ledger entry
        3. Deduct from customer balance
        4. If sale_id provided, update sale payment status if fully paid
        
        Uses transaction to ensure atomicity.
        
        Returns: Created payment ledger entry
        Raises: ValidationError, BusinessLogicError
        """
    
    def get_customer_payment_history(self, customer_id: int) -> List[PaymentLedgerEntry]:
        """Get all payments made by customer"""
    
    def get_customer_credit_sales(self, customer_id: int) -> List[Sale]:
        """Get all credit sales for customer"""
    
    def calculate_customer_balance(self, customer_id: int) -> Decimal:
        """
        Calculate customer balance from scratch.
        
        Sum of all amount_due from sales minus sum of all payments.
        Used for verification and reconciliation.
        """
    
    # Analytics
    
    def get_total_outstanding_credit(self) -> Decimal:
        """Get total amount owed by all customers"""
    
    def get_credit_sales_summary(self, start_date: datetime, end_date: datetime) -> dict:
        """
        Get credit sales analytics for date range.
        
        Returns:
        {
            'total_credit_sales': Decimal,
            'total_payments_received': Decimal,
            'outstanding_balance': Decimal,
            'num_customers_with_balance': int
        }
        """
```


#### Updated SalesService

```python
class SalesService:
    # Add customer_service dependency
    
    def __init__(
        self,
        product_repository: ProductRepository,
        sale_repository: SaleRepository,
        inventory_service: InventoryService,
        customer_service: CustomerService,  # New dependency
        config: Optional[Config] = None
    ):
        # Initialize dependencies
    
    def process_sale(
        self,
        cart: Cart,
        cashier: User,
        customer_name: str = "Walk-in Customer",
        payment_type: str = "Cash",
        customer_id: Optional[int] = None,  # New parameter
        amount_paid: Optional[Decimal] = None  # New parameter
    ) -> Sale:
        """
        Process sale with optional credit support.
        
        Logic:
        1. If amount_paid is None, default to cart.total (full payment)
        2. Calculate amount_due = cart.total - amount_paid
        3. If amount_due > 0, require customer_id
        4. Calculate payment_status based on amounts
        5. Create sale with credit fields
        6. If credit sale, update customer balance
        7. Update inventory
        
        Returns: Completed sale
        Raises: ValidationError, BusinessLogicError
        """
```

### UI Components

#### Customer Ledger Dashboard View

```python
class CustomerLedgerView(tk.Frame):
    """Main dashboard for customer credit management"""
    
    Components:
    - Search bar (name or phone)
    - Customer list (name, phone, balance)
    - Customer details panel
      - Name, phone, email
      - Total balance due
      - "Receive Payment" button
    - Credit sales table
      - Bill number, date, total, paid, due, status
    - Payment history table
      - Date, amount, received by, notes
    
    Methods:
    - search_customers()
    - select_customer()
    - show_customer_details()
    - open_receive_payment_dialog()
    - refresh_customer_data()
```

#### Receive Payment Dialog

```python
class ReceivePaymentDialog(tk.Toplevel):
    """Dialog for recording customer payments"""
    
    Components:
    - Customer name (read-only)
    - Current balance (read-only)
    - Amount input field
    - Sale selection dropdown (optional - link to specific sale)
    - Notes text area
    - Confirm/Cancel buttons
    
    Validation:
    - Amount > 0
    - Amount <= customer balance
    
    Methods:
    - validate_amount()
    - process_payment()
```


#### Add Customer Dialog

```python
class AddCustomerDialog(tk.Toplevel):
    """Dialog for registering new customers"""
    
    Components:
    - Name input field (required)
    - Phone input field (required)
    - Email input field (optional)
    - Save/Cancel buttons
    
    Validation:
    - Name not empty
    - Phone not empty
    - Phone not already registered
    
    Methods:
    - validate_inputs()
    - save_customer()
```

#### Updated Cashier Dashboard View

```python
class CashierDashboardView:
    # Add new components to checkout section
    
    Components (additions):
    - Customer selection dropdown
      - Shows: "Select Customer (Optional)"
      - Lists all customers: "Name - Phone"
      - "Add New Customer" button next to dropdown
    - Amount Received input field
      - Default: Grand Total
      - Editable for partial payments
    - Amount Due display (read-only)
      - Calculated: Grand Total - Amount Received
      - Shows in red if > 0
    - Credit sale confirmation dialog
      - Shows when Amount Due > 0
      - Displays: Customer, Amount Paid, Amount Due
      - Requires confirmation before processing
    
    Methods (additions):
    - on_customer_selected()
    - on_amount_received_changed()
    - calculate_amount_due()
    - show_credit_confirmation()
    - validate_credit_sale()
```

#### Updated Bill Formatter

```python
class BillFormatter:
    def format_bill(self, sale: Sale) -> str:
        """
        Format bill with credit information if applicable.
        
        Additions for credit sales:
        - Customer name and phone (if credit sale)
        - Payment Status line
        - Amount Paid line (if not fully paid)
        - Amount Due line (if not fully paid)
        - "PAID IN FULL" stamp (if fully paid)
        """
```


## Data Models

### Complete Model Specifications

The models follow the existing pattern in the codebase with validation methods and type safety using Decimal for monetary values.

**Key Design Decisions:**
- Use Decimal for all monetary amounts to avoid floating-point precision issues
- Maintain backward compatibility with existing Sale model by making new fields optional
- Follow existing validation patterns with ValidationError exceptions
- Use datetime for all timestamps with automatic defaults

## Correctness Properties

A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.

### Property Reflection

After analyzing all acceptance criteria, I identified the following redundancies:
- Properties 2.6 and 9.1 both test that credit sales add to customer balance (combined into Property 3)
- Properties 4.4 and 9.2 both test that payments subtract from customer balance (combined into Property 4)
- Properties 1.7 and 9.6 both test updated_date changes (combined into Property 2)
- Properties 2.3, 2.4, 2.5 can be combined into a single comprehensive payment status calculation property (Property 5)
- Properties 11.1 and 11.2 can be combined into a single validation property (Property 11)

### Properties

Property 1: Customer creation stores all required fields
*For any* valid customer with name and phone, creating the customer should result in a stored record containing customer_id, name, phone, email, total_balance_due (initialized to 0), created_date, and updated_date
**Validates: Requirements 1.1**

Property 2: Customer updates modify timestamp
*For any* customer, when any field is updated, the updated_date should be greater than the previous updated_date
**Validates: Requirements 1.7, 9.6**

Property 3: Credit sales increase customer balance
*For any* credit sale with amount_due > 0, creating the sale should increase the customer's total_balance_due by exactly amount_due
**Validates: Requirements 2.6, 9.1**

Property 4: Payments decrease customer balance
*For any* payment with valid amount, recording the payment should decrease the customer's total_balance_due by exactly the payment amount
**Validates: Requirements 4.4, 9.2**

Property 5: Payment status calculation correctness
*For any* sale, the payment_status should be 'Unpaid' when amount_paid = 0, 'Partial' when 0 < amount_paid < total, and 'Paid' when amount_paid >= total
**Validates: Requirements 2.3, 2.4, 2.5**

Property 6: Amount due calculation
*For any* sale with amount_paid specified, the amount_due should equal (total - amount_paid)
**Validates: Requirements 2.1**

Property 7: Customer search by name is case-insensitive and partial
*For any* set of customers and search term, all returned customers should have names containing the search term (case-insensitive), and all customers with matching names should be returned
**Validates: Requirements 1.2**

Property 8: Customer search by phone is partial match
*For any* set of customers and phone search digits, all returned customers should have phone numbers containing those digits, and all customers with matching phones should be returned
**Validates: Requirements 1.3**

Property 9: Customer validation rejects empty required fields
*For any* customer creation attempt with empty or whitespace-only name or phone, the system should reject the creation with a validation error
**Validates: Requirements 1.4**

Property 10: Customer ID uniqueness
*For any* set of created customers, all customer_ids should be unique and positive integers
**Validates: Requirements 1.6**

Property 11: Sale payment amount validation
*For any* sale creation attempt, if amount_paid is negative or greater than total, the system should reject the sale with a validation error
**Validates: Requirements 11.1, 11.2**

Property 12: Credit sale requires customer
*For any* sale with amount_due > 0, the sale must have a valid customer_id, otherwise the system should reject the sale
**Validates: Requirements 2.2, 11.3**

Property 13: Credit sale links to customer
*For any* credit sale (amount_due > 0), the sale record should contain the customer_id of the selected customer
**Validates: Requirements 2.8**

Property 14: Payment ledger entry completeness
*For any* payment, the ledger entry should contain ledger_id, customer_id, amount_paid, payment_date, received_by, and notes (may be empty)
**Validates: Requirements 4.1**

Property 15: Payment validation prevents negative amounts
*For any* payment attempt with amount <= 0, the system should reject the payment with a validation error
**Validates: Requirements 4.5**

Property 16: Payment validation prevents overpayment
*For any* payment attempt where amount > customer's total_balance_due, the system should reject the payment with a validation error
**Validates: Requirements 11.4**

Property 17: Payment date is automatically set
*For any* payment, the payment_date should be set to a timestamp at or after the payment creation time
**Validates: Requirements 4.6**

Property 18: Payment stores cashier information
*For any* payment, the received_by field should contain the cashier_id of the user who processed the payment
**Validates: Requirements 4.7**

Property 19: Balance never goes negative
*For any* sequence of credit sales and payments, the customer's total_balance_due should never be negative
**Validates: Requirements 9.4**

Property 20: Balance calculation consistency
*For any* customer, the total_balance_due should equal the sum of all amount_due from their sales minus the sum of all amount_paid from their payment ledger entries
**Validates: Requirements 9.5**

Property 21: Customer deletion protection
*For any* customer with total_balance_due > 0, attempting to delete the customer should be rejected with a business logic error
**Validates: Requirements 11.5**

Property 22: Bill formatting includes credit information
*For any* credit sale (amount_due > 0), the formatted bill should contain payment_status, amount_paid, amount_due, customer name, and customer phone
**Validates: Requirements 7.1, 7.2, 7.3, 7.5**

Property 23: Credit sales reporting accuracy
*For any* date range, the total outstanding credit should equal the sum of total_balance_due for all customers with balance > 0
**Validates: Requirements 10.1**


## Error Handling

### Validation Errors

**Customer Validation:**
- Empty or whitespace name → ValidationError("name", "Customer name cannot be empty")
- Empty or whitespace phone → ValidationError("phone", "Phone number cannot be empty")
- Negative balance → ValidationError("total_balance_due", "Balance cannot be negative")
- Duplicate phone number → BusinessLogicError("Phone number already registered")

**Sale Validation:**
- Credit sale without customer → BusinessLogicError("Customer required for credit sales")
- Invalid customer_id → BusinessLogicError("Customer does not exist")
- amount_paid < 0 → ValidationError("amount_paid", "Payment amount cannot be negative")
- amount_paid > total → ValidationError("amount_paid", "Payment cannot exceed total")
- amount_due < 0 → ValidationError("amount_due", "Amount due cannot be negative")

**Payment Validation:**
- amount_paid <= 0 → ValidationError("amount_paid", "Payment must be greater than zero")
- amount_paid > customer balance → BusinessLogicError("Payment exceeds customer balance")
- Invalid customer_id → BusinessLogicError("Customer does not exist")
- Invalid cashier_id → ValidationError("received_by", "Invalid cashier ID")

### Database Errors

**Foreign Key Violations:**
- Sale with non-existent customer_id → DatabaseError with rollback
- Payment with non-existent customer_id → DatabaseError with rollback
- Payment with non-existent sale_id → DatabaseError with rollback

**Transaction Failures:**
- All credit sale operations (sale creation + balance update) wrapped in transaction
- All payment operations (ledger entry + balance update) wrapped in transaction
- Any failure triggers rollback to maintain consistency

### Business Logic Errors

**Customer Deletion:**
- Attempt to delete customer with balance > 0 → BusinessLogicError("Cannot delete customer with outstanding balance")

**Insufficient Stock:**
- Existing inventory validation continues to apply for all sales (credit or cash)

## Testing Strategy

### Dual Testing Approach

The testing strategy employs both unit tests and property-based tests as complementary approaches:

**Unit Tests:**
- Specific examples demonstrating correct behavior
- Edge cases (empty email, zero payment, exact balance payment)
- Error conditions (invalid customer, overpayment, negative amounts)
- Integration points between components
- UI interactions and dialog flows

**Property-Based Tests:**
- Universal properties across all inputs (see Correctness Properties section)
- Comprehensive input coverage through randomization
- Each property test runs minimum 100 iterations
- Tests validate invariants and calculations hold for all valid inputs

### Property-Based Testing Configuration

**Library Selection:**
- Python: Use `hypothesis` library for property-based testing
- Install: `pip install hypothesis`

**Test Configuration:**
- Minimum 100 iterations per property test (configured via `@given` decorator settings)
- Each test tagged with comment referencing design property
- Tag format: `# Feature: customer-credit-ledger, Property N: [property description]`

**Example Property Test Structure:**

```python
from hypothesis import given, strategies as st
from decimal import Decimal

@given(
    customer_name=st.text(min_size=1, max_size=100),
    phone=st.text(min_size=1, max_size=20),
    amount_due=st.decimals(min_value=Decimal("0.01"), max_value=Decimal("10000"))
)
def test_credit_sale_increases_balance(customer_name, phone, amount_due):
    # Feature: customer-credit-ledger, Property 3: Credit sales increase customer balance
    
    # Create customer
    customer = customer_service.create_customer(customer_name, phone)
    initial_balance = customer.total_balance_due
    
    # Create credit sale
    # ... sale creation logic ...
    
    # Verify balance increased by amount_due
    updated_customer = customer_service.get_customer(customer.customer_id)
    assert updated_customer.total_balance_due == initial_balance + amount_due
```

### Test Coverage Requirements

**Repository Layer:**
- Unit tests for all CRUD operations
- Property tests for search functionality (Properties 7, 8)
- Property tests for balance calculations (Property 20)

**Service Layer:**
- Unit tests for business logic flows
- Property tests for validation rules (Properties 9, 11, 12, 15, 16)
- Property tests for balance updates (Properties 3, 4, 19)
- Property tests for payment status calculation (Property 5)

**Model Layer:**
- Unit tests for validation methods
- Property tests for field completeness (Properties 1, 14)
- Property tests for calculations (Property 6)

**Integration Tests:**
- End-to-end credit sale flow
- End-to-end payment flow
- Transaction rollback scenarios
- UI component interactions

### Migration Testing

**Database Migration:**
- Test migration script on copy of production database
- Verify all existing sales have default values for new fields
- Verify foreign key constraints are properly created
- Test rollback procedure

**Backward Compatibility:**
- Verify existing cash sales continue to work
- Verify existing reports include new credit sales
- Verify bill formatting works for both old and new sales

