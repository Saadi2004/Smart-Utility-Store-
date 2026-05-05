"""Customer repository for database operations"""
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from src.models.customer import Customer
from src.models.payment_ledger import PaymentLedgerEntry
from src.database.database_manager import DatabaseManager
from src.exceptions import DatabaseError, BusinessLogicError


class CustomerRepository:
    """Repository for Customer CRUD operations and payment ledger management"""
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize the CustomerRepository.
        
        Args:
            db_manager: DatabaseManager instance for database operations
        """
        self.db_manager = db_manager
    
    def create(self, customer: Customer) -> Customer:
        """
        Create a new customer in the database.
        
        Args:
            customer: Customer object to create
        
        Returns:
            Customer: Created customer with assigned customer_id
        
        Raises:
            DatabaseError: If creation fails
        """
        try:
            customer.validate()
            
            query = """
                INSERT INTO customers (name, phone, email, total_balance_due, created_date, updated_date)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            params = (
                customer.name,
                customer.phone,
                customer.email,
                float(customer.total_balance_due),
                customer.created_date.isoformat(),
                customer.updated_date.isoformat()
            )
            
            customer_id = self.db_manager.execute_command(query, params)
            customer.customer_id = customer_id
            
            return customer
        except Exception as e:
            raise DatabaseError(f"Failed to create customer: {str(e)}", e)
    
    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        """
        Retrieve a customer by ID.
        
        Args:
            customer_id: ID of the customer to retrieve
        
        Returns:
            Customer if found, None otherwise
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = "SELECT * FROM customers WHERE customer_id = ?"
            results = self.db_manager.execute_query(query, (customer_id,))
            
            if not results:
                return None
            
            return self._row_to_customer(results[0])
        except Exception as e:
            raise DatabaseError(f"Failed to get customer by ID: {str(e)}", e)
    
    def get_by_phone(self, phone: str) -> Optional[Customer]:
        """
        Retrieve a customer by exact phone match.
        
        Args:
            phone: Phone number to search for
        
        Returns:
            Customer if found, None otherwise
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = "SELECT * FROM customers WHERE phone = ?"
            results = self.db_manager.execute_query(query, (phone,))
            
            if not results:
                return None
            
            return self._row_to_customer(results[0])
        except Exception as e:
            raise DatabaseError(f"Failed to get customer by phone: {str(e)}", e)
    
    def search_by_name(self, name: str) -> List[Customer]:
        """
        Search customers by name (case-insensitive, partial match).
        
        Args:
            name: Name to search for
        
        Returns:
            List of matching customers
        
        Raises:
            DatabaseError: If search fails
        """
        try:
            search_pattern = f"%{name}%"
            query = """
                SELECT * FROM customers
                WHERE LOWER(name) LIKE LOWER(?)
                ORDER BY name
            """
            results = self.db_manager.execute_query(query, (search_pattern,))
            
            return [self._row_to_customer(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to search customers by name: {str(e)}", e)
    
    def search_by_phone(self, phone: str) -> List[Customer]:
        """
        Search customers by phone (partial match).
        
        Args:
            phone: Phone digits to search for
        
        Returns:
            List of matching customers
        
        Raises:
            DatabaseError: If search fails
        """
        try:
            search_pattern = f"%{phone}%"
            query = """
                SELECT * FROM customers
                WHERE phone LIKE ?
                ORDER BY name
            """
            results = self.db_manager.execute_query(query, (search_pattern,))
            
            return [self._row_to_customer(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to search customers by phone: {str(e)}", e)
    
    def update(self, customer: Customer) -> Customer:
        """
        Update an existing customer.
        
        Args:
            customer: Customer object with updated data
        
        Returns:
            Updated customer
        
        Raises:
            DatabaseError: If update fails
        """
        try:
            customer.validate()
            
            # Update the updated_date timestamp
            customer.updated_date = datetime.now()
            
            query = """
                UPDATE customers
                SET name = ?, phone = ?, email = ?, total_balance_due = ?, updated_date = ?
                WHERE customer_id = ?
            """
            params = (
                customer.name,
                customer.phone,
                customer.email,
                float(customer.total_balance_due),
                customer.updated_date.isoformat(),
                customer.customer_id
            )
            
            rows_affected = self.db_manager.execute_command(query, params)
            
            if rows_affected == 0:
                raise DatabaseError(f"Customer with ID {customer.customer_id} not found", None)
            
            return customer
        except Exception as e:
            raise DatabaseError(f"Failed to update customer: {str(e)}", e)
    
    def update_balance(self, customer_id: int, amount_change: Decimal) -> None:
        """
        Update customer balance (add or subtract amount).
        
        Args:
            customer_id: ID of the customer
            amount_change: Amount to add (positive) or subtract (negative)
        
        Raises:
            DatabaseError: If update fails
        """
        try:
            query = """
                UPDATE customers
                SET total_balance_due = total_balance_due + ?,
                    updated_date = ?
                WHERE customer_id = ?
            """
            params = (
                float(amount_change),
                datetime.now().isoformat(),
                customer_id
            )
            
            rows_affected = self.db_manager.execute_command(query, params)
            
            if rows_affected == 0:
                raise DatabaseError(f"Customer with ID {customer_id} not found", None)
        except Exception as e:
            raise DatabaseError(f"Failed to update customer balance: {str(e)}", e)
    
    def delete(self, customer_id: int) -> bool:
        """
        Delete a customer (only if balance is zero).
        
        Args:
            customer_id: ID of the customer to delete
        
        Returns:
            True if deleted, False if not found
        
        Raises:
            BusinessLogicError: If customer has outstanding balance
            DatabaseError: If deletion fails
        """
        try:
            # Check if customer has outstanding balance
            customer = self.get_by_id(customer_id)
            if customer and customer.has_outstanding_balance():
                raise BusinessLogicError("Cannot delete customer with outstanding balance")
            
            query = "DELETE FROM customers WHERE customer_id = ?"
            rows_affected = self.db_manager.execute_command(query, (customer_id,))
            
            return rows_affected > 0
        except BusinessLogicError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to delete customer: {str(e)}", e)
    
    def get_all(self) -> List[Customer]:
        """
        Retrieve all customers.
        
        Returns:
            List of all customers
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = "SELECT * FROM customers ORDER BY name"
            results = self.db_manager.execute_query(query)
            
            return [self._row_to_customer(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to get all customers: {str(e)}", e)
    
    def get_customers_with_balance(self) -> List[Customer]:
        """
        Retrieve customers with outstanding balance.
        
        Returns:
            List of customers with balance > 0
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = """
                SELECT * FROM customers
                WHERE total_balance_due > 0
                ORDER BY total_balance_due DESC, name
            """
            results = self.db_manager.execute_query(query)
            
            return [self._row_to_customer(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to get customers with balance: {str(e)}", e)
    
    # Payment Ledger operations
    
    def add_payment(self, payment: PaymentLedgerEntry) -> PaymentLedgerEntry:
        """
        Record a payment in the ledger.
        
        Args:
            payment: PaymentLedgerEntry object to create
        
        Returns:
            PaymentLedgerEntry with assigned ledger_id
        
        Raises:
            DatabaseError: If creation fails
        """
        try:
            payment.validate()
            
            query = """
                INSERT INTO payment_ledger (customer_id, sale_id, amount_paid, payment_date, received_by, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            params = (
                payment.customer_id,
                payment.sale_id,
                float(payment.amount_paid),
                payment.payment_date.isoformat(),
                payment.received_by,
                payment.notes
            )
            
            ledger_id = self.db_manager.execute_command(query, params)
            payment.ledger_id = ledger_id
            
            return payment
        except Exception as e:
            raise DatabaseError(f"Failed to add payment: {str(e)}", e)
    
    def get_payment_history(self, customer_id: int) -> List[PaymentLedgerEntry]:
        """
        Get all payments for a customer.
        
        Args:
            customer_id: ID of the customer
        
        Returns:
            List of payment ledger entries ordered by date descending
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = """
                SELECT * FROM payment_ledger
                WHERE customer_id = ?
                ORDER BY payment_date DESC
            """
            results = self.db_manager.execute_query(query, (customer_id,))
            
            return [self._row_to_payment(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to get payment history: {str(e)}", e)
    
    def get_payments_by_sale(self, sale_id: int) -> List[PaymentLedgerEntry]:
        """
        Get all payments linked to a specific sale.
        
        Args:
            sale_id: ID of the sale
        
        Returns:
            List of payment ledger entries
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = """
                SELECT * FROM payment_ledger
                WHERE sale_id = ?
                ORDER BY payment_date DESC
            """
            results = self.db_manager.execute_query(query, (sale_id,))
            
            return [self._row_to_payment(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to get payments by sale: {str(e)}", e)
    
    def get_payments_by_date_range(self, start_date: datetime, end_date: datetime) -> List[PaymentLedgerEntry]:
        """
        Get payments within date range.
        
        Args:
            start_date: Start of date range
            end_date: End of date range
        
        Returns:
            List of payment ledger entries
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            query = """
                SELECT * FROM payment_ledger
                WHERE payment_date >= ? AND payment_date <= ?
                ORDER BY payment_date DESC
            """
            params = (start_date.isoformat(), end_date.isoformat())
            results = self.db_manager.execute_query(query, params)
            
            return [self._row_to_payment(row) for row in results]
        except Exception as e:
            raise DatabaseError(f"Failed to get payments by date range: {str(e)}", e)
    
    def _row_to_customer(self, row: dict) -> Customer:
        """
        Convert a database row to a Customer object.
        
        Args:
            row: Dictionary representing a database row
        
        Returns:
            Customer object
        """
        return Customer(
            customer_id=row['customer_id'],
            name=row['name'],
            phone=row['phone'],
            email=row.get('email', ''),
            total_balance_due=Decimal(str(row['total_balance_due'])),
            created_date=datetime.fromisoformat(row['created_date']),
            updated_date=datetime.fromisoformat(row['updated_date'])
        )
    
    def _row_to_payment(self, row: dict) -> PaymentLedgerEntry:
        """
        Convert a database row to a PaymentLedgerEntry object.
        
        Args:
            row: Dictionary representing a database row
        
        Returns:
            PaymentLedgerEntry object
        """
        return PaymentLedgerEntry(
            ledger_id=row['ledger_id'],
            customer_id=row['customer_id'],
            sale_id=row.get('sale_id'),
            amount_paid=Decimal(str(row['amount_paid'])),
            payment_date=datetime.fromisoformat(row['payment_date']),
            received_by=row['received_by'],
            notes=row.get('notes', '')
        )
