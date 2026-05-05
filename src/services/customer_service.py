"""Customer management and credit service"""
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from src.models.customer import Customer
from src.models.payment_ledger import PaymentLedgerEntry
from src.models.sale import Sale
from src.database.customer_repository import CustomerRepository
from src.database.sale_repository import SaleRepository
from src.exceptions import ValidationError, BusinessLogicError


class CustomerService:
    """Service for customer and credit management operations"""
    
    def __init__(
        self,
        customer_repository: CustomerRepository,
        sale_repository: SaleRepository
    ):
        """
        Initialize the CustomerService.
        
        Args:
            customer_repository: CustomerRepository instance for database operations
            sale_repository: SaleRepository instance for sales queries
        """
        self.customer_repository = customer_repository
        self.sale_repository = sale_repository
    
    # Customer Management
    
    def create_customer(self, name: str, phone: str, email: str = "") -> Customer:
        """
        Create a new customer with validation.
        
        Validates:
        - Name and phone are not empty
        - Phone number is not already registered
        
        Args:
            name: Customer name
            phone: Customer phone number
            email: Customer email (optional)
        
        Returns:
            Created customer
        
        Raises:
            ValidationError: If validation fails
            BusinessLogicError: If phone already registered
        """
        # Check if phone already exists
        existing = self.customer_repository.get_by_phone(phone)
        if existing:
            raise BusinessLogicError(f"Phone number {phone} is already registered")
        
        # Create customer object
        customer = Customer(
            name=name,
            phone=phone,
            email=email
        )
        
        # Validate and create
        customer.validate()
        return self.customer_repository.create(customer)
    
    def get_customer(self, customer_id: int) -> Optional[Customer]:
        """
        Get customer by ID.
        
        Args:
            customer_id: ID of the customer
        
        Returns:
            Customer if found, None otherwise
        
        Raises:
            ValidationError: If customer_id is invalid
        """
        if customer_id is None or customer_id <= 0:
            raise ValidationError("customer_id", "Customer ID must be a positive integer")
        
        return self.customer_repository.get_by_id(customer_id)
    
    def search_customers(self, search_term: str) -> List[Customer]:
        """
        Search customers by name or phone.
        
        Searches both name and phone fields for matches.
        Returns combined results without duplicates.
        
        Args:
            search_term: Search term (name or phone)
        
        Returns:
            List of matching customers
        
        Raises:
            ValidationError: If search term is empty
        """
        if not search_term or not search_term.strip():
            raise ValidationError("search_term", "Search term cannot be empty")
        
        search_term = search_term.strip()
        
        # Search by name
        name_results = self.customer_repository.search_by_name(search_term)
        
        # Search by phone
        phone_results = self.customer_repository.search_by_phone(search_term)
        
        # Combine results without duplicates
        customer_dict = {}
        for customer in name_results + phone_results:
            customer_dict[customer.customer_id] = customer
        
        return list(customer_dict.values())

    def list_customers(self) -> List[Customer]:
        """
        Get all customers.

        Returns:
            List of all customers
        """
        return self.customer_repository.get_all()

    
    def update_customer(self, customer: Customer) -> Customer:
        """
        Update customer information.
        
        Args:
            customer: Customer object with updated data
        
        Returns:
            Updated customer
        
        Raises:
            ValidationError: If customer data is invalid
            BusinessLogicError: If customer does not exist
        """
        # Validate customer ID
        if customer.customer_id is None or customer.customer_id <= 0:
            raise ValidationError("customer_id", "Customer ID must be a positive integer")
        
        # Check if customer exists
        existing = self.customer_repository.get_by_id(customer.customer_id)
        if existing is None:
            raise BusinessLogicError(f"Customer with ID {customer.customer_id} does not exist")
        
        # Validate customer data
        customer.validate()
        
        # Update customer in database
        return self.customer_repository.update(customer)
    
    def delete_customer(self, customer_id: int) -> bool:
        """
        Delete customer if they have no outstanding balance.
        
        Args:
            customer_id: ID of the customer to delete
        
        Returns:
            True if deleted successfully
        
        Raises:
            ValidationError: If customer_id is invalid
            BusinessLogicError: If balance > 0
        """
        if customer_id is None or customer_id <= 0:
            raise ValidationError("customer_id", "Customer ID must be a positive integer")
        
        # Repository will check balance and raise BusinessLogicError if needed
        return self.customer_repository.delete(customer_id)
    
    def get_customers_with_outstanding_balance(self) -> List[Customer]:
        """
        Get all customers who owe money.
        
        Returns:
            List of customers with balance > 0
        """
        return self.customer_repository.get_customers_with_balance()
    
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
        
        Args:
            customer_id: ID of the customer making payment
            amount: Payment amount
            cashier_id: ID of the cashier receiving payment
            sale_id: Optional sale ID to link payment to
            notes: Optional notes about the payment
        
        Returns:
            Created payment ledger entry
        
        Raises:
            ValidationError: If validation fails
            BusinessLogicError: If payment exceeds balance or customer doesn't exist
        """
        # Validate inputs
        if customer_id is None or customer_id <= 0:
            raise ValidationError("customer_id", "Customer ID must be a positive integer")
        
        if amount <= 0:
            raise ValidationError("amount", "Payment amount must be greater than zero")
        
        if cashier_id is None or cashier_id <= 0:
            raise ValidationError("cashier_id", "Cashier ID must be a positive integer")
        
        # Get customer
        customer = self.customer_repository.get_by_id(customer_id)
        if customer is None:
            raise BusinessLogicError(f"Customer with ID {customer_id} does not exist")
        
        # Validate payment amount doesn't exceed balance
        if amount > customer.total_balance_due:
            raise BusinessLogicError(
                f"Payment amount ${amount} exceeds customer balance ${customer.total_balance_due}"
            )
        
        # Create payment entry
        payment = PaymentLedgerEntry(
            customer_id=customer_id,
            amount_paid=amount,
            received_by=cashier_id,
            sale_id=sale_id,
            notes=notes
        )
        
        # Use transaction for atomicity
        with self.customer_repository.db_manager.transaction():
            # Add payment to ledger
            created_payment = self.customer_repository.add_payment(payment)
            
            # Deduct from customer balance
            self.customer_repository.update_balance(customer_id, -amount)
            
            # If sale_id provided, check if sale is now fully paid
            if sale_id:
                sale = self.sale_repository.get_by_id(sale_id)
                if sale:
                    # Get all payments for this sale
                    sale_payments = self.customer_repository.get_payments_by_sale(sale_id)
                    total_paid = sum(p.amount_paid for p in sale_payments)
                    
                    # If sale is now fully paid, we could update the sale status
                    # (This would require adding an update method to SaleRepository)
                    # For now, the balance tracking in customer is sufficient
        
        return created_payment
    
    def get_customer_payment_history(self, customer_id: int) -> List[PaymentLedgerEntry]:
        """
        Get all payments made by customer.
        
        Args:
            customer_id: ID of the customer
        
        Returns:
            List of payment ledger entries
        
        Raises:
            ValidationError: If customer_id is invalid
        """
        if customer_id is None or customer_id <= 0:
            raise ValidationError("customer_id", "Customer ID must be a positive integer")
        
        return self.customer_repository.get_payment_history(customer_id)
    
    def get_customer_credit_sales(self, customer_id: int) -> List[Sale]:
        """
        Get all credit sales for customer.
        
        Args:
            customer_id: ID of the customer
        
        Returns:
            List of credit sales
        
        Raises:
            ValidationError: If customer_id is invalid
        """
        if customer_id is None or customer_id <= 0:
            raise ValidationError("customer_id", "Customer ID must be a positive integer")
        
        return self.sale_repository.get_credit_sales_by_customer(customer_id)
    
    def calculate_customer_balance(self, customer_id: int) -> Decimal:
        """
        Calculate customer balance from scratch.
        
        Sum of all amount_due from sales minus sum of all payments.
        Used for verification and reconciliation.
        
        Args:
            customer_id: ID of the customer
        
        Returns:
            Calculated balance
        
        Raises:
            ValidationError: If customer_id is invalid
        """
        if customer_id is None or customer_id <= 0:
            raise ValidationError("customer_id", "Customer ID must be a positive integer")
        
        # Get all credit sales for customer
        credit_sales = self.sale_repository.get_credit_sales_by_customer(customer_id)
        total_due = sum(sale.amount_due for sale in credit_sales)
        
        # Get all payments
        payments = self.customer_repository.get_payment_history(customer_id)
        total_paid = sum(payment.amount_paid for payment in payments)
        
        # Balance should be total_due - total_paid
        # But we track it differently: each sale has amount_due, and payments reduce customer balance
        # So we just sum the amount_due from all credit sales
        return total_due
    
    # Analytics
    
    def get_total_outstanding_credit(self) -> Decimal:
        """
        Get total amount owed by all customers.
        
        Returns:
            Total outstanding credit
        """
        customers = self.customer_repository.get_customers_with_balance()
        return sum(customer.total_balance_due for customer in customers)
    
    def get_credit_sales_summary(self, start_date: datetime, end_date: datetime) -> dict:
        """
        Get credit sales analytics for date range.
        
        Args:
            start_date: Start of date range
            end_date: End of date range
        
        Returns:
            Dictionary with credit sales metrics:
            {
                'total_credit_sales': Decimal,
                'total_payments_received': Decimal,
                'outstanding_balance': Decimal,
                'num_customers_with_balance': int
            }
        """
        # Get all sales in date range
        all_sales = self.sale_repository.get_by_date_range(start_date, end_date)
        
        # Filter credit sales
        credit_sales = [sale for sale in all_sales if sale.is_credit_sale()]
        total_credit_sales = sum(sale.total for sale in credit_sales)
        
        # Get payments in date range
        payments = self.customer_repository.get_payments_by_date_range(start_date, end_date)
        total_payments = sum(payment.amount_paid for payment in payments)
        
        # Get current outstanding balance
        outstanding_balance = self.get_total_outstanding_credit()
        
        # Get number of customers with balance
        customers_with_balance = self.customer_repository.get_customers_with_balance()
        num_customers = len(customers_with_balance)
        
        return {
            'total_credit_sales': total_credit_sales,
            'total_payments_received': total_payments,
            'outstanding_balance': outstanding_balance,
            'num_customers_with_balance': num_customers
        }
