"""Sale repository for database operations"""
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from src.models.sale import Sale, SaleItem
from src.database.database_manager import DatabaseManager
from src.exceptions import DatabaseError


class SaleRepository:
    """Repository for Sale CRUD and date range query operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize the SaleRepository.
        
        Args:
            db_manager: DatabaseManager instance for database operations
        """
        self.db_manager = db_manager
    
    def create(self, sale: Sale) -> Sale:
        """
        Create a new sale with its items in the database.
        
        Uses a transaction to ensure both sale and sale_items are created atomically.
        
        Args:
            sale: Sale object to create (with items)
        
        Returns:
            Sale: Created sale with assigned sale_id and item IDs
        
        Raises:
            DatabaseError: If creation fails
        """
        try:
            sale.validate()
            
            # Use transaction to ensure atomicity
            with self.db_manager.transaction():
                # Insert the sale with credit fields
                sale_query = """
                    INSERT INTO sales (
                        bill_number, cashier_id, customer_name, payment_type, 
                        subtotal, tax_amount, total, sale_date,
                        customer_id, amount_paid, amount_due, payment_status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """
                sale_params = (
                    sale.bill_number,
                    sale.cashier_id,
                    sale.customer_name,
                    sale.payment_type,
                    float(sale.subtotal),
                    float(sale.tax_amount),
                    float(sale.total),
                    sale.sale_date.isoformat(),
                    sale.customer_id,
                    float(sale.amount_paid),
                    float(sale.amount_due),
                    sale.payment_status
                )
                
                sale_id = self.db_manager.execute_command(sale_query, sale_params, auto_commit=False)
                sale.sale_id = sale_id
                
                # Insert sale items
                item_query = """
                    INSERT INTO sale_items (sale_id, product_id, product_name, quantity, unit_price, unit_cost, line_total)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """
                
                for item in sale.items:
                    item_params = (
                        sale_id,
                        item.product_id,
                        item.product_name,
                        item.quantity,
                        float(item.unit_price),
                        float(item.unit_cost) if item.unit_cost is not None else 0.0,
                        float(item.line_total)
                    )
                    
                    item_id = self.db_manager.execute_command(item_query, item_params, auto_commit=False)
                    item.sale_id = sale_id
                    item.sale_item_id = item_id
            
            return sale
        except Exception as e:
            raise DatabaseError(f"Failed to create sale: {str(e)}", e)
    
    def get_by_id(self, sale_id: int) -> Optional[Sale]:
        """
        Retrieve a sale by ID with all its items.
        
        Args:
            sale_id: ID of the sale to retrieve
        
        Returns:
            Sale if found (with items), None otherwise
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            # Get the sale
            sale_query = "SELECT * FROM sales WHERE sale_id = ?"
            sale_results = self.db_manager.execute_query(sale_query, (sale_id,))
            
            if not sale_results:
                return None
            
            # Get the sale items
            items_query = "SELECT * FROM sale_items WHERE sale_id = ?"
            items_results = self.db_manager.execute_query(items_query, (sale_id,))
            
            items = [self._row_to_sale_item(row) for row in items_results]
            
            return self._row_to_sale(sale_results[0], items)
        except Exception as e:
            raise DatabaseError(f"Failed to get sale by ID: {str(e)}", e)
    
    def get_by_bill_number(self, bill_number: str) -> Optional[Sale]:
        """
        Retrieve a sale by bill number with all its items.
        
        Args:
            bill_number: Bill number of the sale to retrieve
        
        Returns:
            Sale if found (with items), None otherwise
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            # Get the sale
            sale_query = "SELECT * FROM sales WHERE bill_number = ?"
            sale_results = self.db_manager.execute_query(sale_query, (bill_number,))
            
            if not sale_results:
                return None
            
            sale_id = sale_results[0]['sale_id']
            
            # Get the sale items
            items_query = "SELECT * FROM sale_items WHERE sale_id = ?"
            items_results = self.db_manager.execute_query(items_query, (sale_id,))
            
            items = [self._row_to_sale_item(row) for row in items_results]
            
            return self._row_to_sale(sale_results[0], items)
        except Exception as e:
            raise DatabaseError(f"Failed to get sale by bill number: {str(e)}", e)
    
    def get_all(self) -> List[Sale]:
        """
        Retrieve all sales with their items.
        
        Returns:
            List of all sales
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            # Get all sales
            sales_query = "SELECT * FROM sales ORDER BY sale_date DESC"
            sales_results = self.db_manager.execute_query(sales_query)
            
            sales = []
            for sale_row in sales_results:
                sale_id = sale_row['sale_id']
                
                # Get items for this sale
                items_query = "SELECT * FROM sale_items WHERE sale_id = ?"
                items_results = self.db_manager.execute_query(items_query, (sale_id,))
                
                items = [self._row_to_sale_item(row) for row in items_results]
                sales.append(self._row_to_sale(sale_row, items))
            
            return sales
        except Exception as e:
            raise DatabaseError(f"Failed to get all sales: {str(e)}", e)
    
    def get_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Sale]:
        """
        Retrieve sales within a date range.
        
        Args:
            start_date: Start of date range (inclusive)
            end_date: End of date range (inclusive)
        
        Returns:
            List of sales within the date range
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            # Get sales in date range
            sales_query = """
                SELECT * FROM sales
                WHERE sale_date >= ? AND sale_date <= ?
                ORDER BY sale_date DESC
            """
            sales_results = self.db_manager.execute_query(
                sales_query,
                (start_date.isoformat(), end_date.isoformat())
            )
            
            sales = []
            for sale_row in sales_results:
                sale_id = sale_row['sale_id']
                
                # Get items for this sale
                items_query = "SELECT * FROM sale_items WHERE sale_id = ?"
                items_results = self.db_manager.execute_query(items_query, (sale_id,))
                
                items = [self._row_to_sale_item(row) for row in items_results]
                sales.append(self._row_to_sale(sale_row, items))
            
            return sales
        except Exception as e:
            raise DatabaseError(f"Failed to get sales by date range: {str(e)}", e)
    
    def get_credit_sales_by_customer(self, customer_id: int) -> List[Sale]:
        """
        Get all credit sales for a customer where amount_due > 0.
        
        Args:
            customer_id: ID of the customer
        
        Returns:
            List of credit sales ordered by date descending
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            # Get credit sales for customer
            sales_query = """
                SELECT * FROM sales
                WHERE customer_id = ? AND amount_due > 0
                ORDER BY sale_date DESC
            """
            sales_results = self.db_manager.execute_query(sales_query, (customer_id,))
            
            sales = []
            for sale_row in sales_results:
                sale_id = sale_row['sale_id']
                
                # Get items for this sale
                items_query = "SELECT * FROM sale_items WHERE sale_id = ?"
                items_results = self.db_manager.execute_query(items_query, (sale_id,))
                
                items = [self._row_to_sale_item(row) for row in items_results]
                sales.append(self._row_to_sale(sale_row, items))
            
            return sales
        except Exception as e:
            raise DatabaseError(f"Failed to get credit sales by customer: {str(e)}", e)
    
    def get_sales_by_payment_status(self, payment_status: str) -> List[Sale]:
        """
        Get sales filtered by payment status.
        
        Args:
            payment_status: Payment status to filter by ('Paid', 'Partial', 'Unpaid')
        
        Returns:
            List of sales with matching payment status
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            # Get sales by payment status
            sales_query = """
                SELECT * FROM sales
                WHERE payment_status = ?
                ORDER BY sale_date DESC
            """
            sales_results = self.db_manager.execute_query(sales_query, (payment_status,))
            
            sales = []
            for sale_row in sales_results:
                sale_id = sale_row['sale_id']
                
                # Get items for this sale
                items_query = "SELECT * FROM sale_items WHERE sale_id = ?"
                items_results = self.db_manager.execute_query(items_query, (sale_id,))
                
                items = [self._row_to_sale_item(row) for row in items_results]
                sales.append(self._row_to_sale(sale_row, items))
            
            return sales
        except Exception as e:
            raise DatabaseError(f"Failed to get sales by payment status: {str(e)}", e)
    
    def get_outstanding_sales(self) -> List[Sale]:
        """
        Get all sales with outstanding balance (Partial or Unpaid).
        
        Returns:
            List of sales with outstanding balance
        
        Raises:
            DatabaseError: If query fails
        """
        try:
            # Get outstanding sales
            sales_query = """
                SELECT * FROM sales
                WHERE payment_status IN ('Partial', 'Unpaid')
                ORDER BY sale_date DESC
            """
            sales_results = self.db_manager.execute_query(sales_query)
            
            sales = []
            for sale_row in sales_results:
                sale_id = sale_row['sale_id']
                
                # Get items for this sale
                items_query = "SELECT * FROM sale_items WHERE sale_id = ?"
                items_results = self.db_manager.execute_query(items_query, (sale_id,))
                
                items = [self._row_to_sale_item(row) for row in items_results]
                sales.append(self._row_to_sale(sale_row, items))
            
            return sales
        except Exception as e:
            raise DatabaseError(f"Failed to get outstanding sales: {str(e)}", e)
    
    def _row_to_sale(self, row: dict, items: List[SaleItem]) -> Sale:
        """
        Convert a database row to a Sale object.
        
        Args:
            row: Dictionary representing a sale database row
            items: List of SaleItem objects for this sale
        
        Returns:
            Sale object
        """
        return Sale(
            sale_id=row['sale_id'],
            bill_number=row['bill_number'],
            cashier_id=row['cashier_id'],
            customer_name=row.get('customer_name', 'Walk-in Customer'),
            payment_type=row.get('payment_type', 'Cash'),
            subtotal=Decimal(str(row['subtotal'])),
            tax_amount=Decimal(str(row['tax_amount'])),
            total=Decimal(str(row['total'])),
            items=items,
            sale_date=datetime.fromisoformat(row['sale_date']),
            # Credit sale fields with backward compatibility
            customer_id=row.get('customer_id'),
            amount_paid=Decimal(str(row['amount_paid'])) if row.get('amount_paid') is not None else Decimal(str(row['total'])),
            amount_due=Decimal(str(row.get('amount_due', 0))),
            payment_status=row.get('payment_status', 'Paid')
        )
    
    def delete(self, sale_id: int) -> bool:
        """
        Delete a sale and its items from the database.
        
        Args:
            sale_id: ID of the sale to delete
        
        Returns:
            True if deleted successfully, False if sale not found
        
        Raises:
            DatabaseError: If deletion fails
        """
        try:
            # Check if sale exists
            sale = self.get_by_id(sale_id)
            if sale is None:
                return False
            
            # Use transaction to ensure atomicity
            with self.db_manager.transaction():
                # Delete sale items first (foreign key constraint)
                items_query = "DELETE FROM sale_items WHERE sale_id = ?"
                self.db_manager.execute_command(items_query, (sale_id,), auto_commit=False)
                
                # Delete the sale
                sale_query = "DELETE FROM sales WHERE sale_id = ?"
                self.db_manager.execute_command(sale_query, (sale_id,), auto_commit=False)
            
            return True
        except Exception as e:
            raise DatabaseError(f"Failed to delete sale: {str(e)}", e)
    
    def delete_all(self) -> int:
        """
        Delete all sales and their items from the database.
        
        WARNING: This operation cannot be undone!
        
        Returns:
            Number of sales deleted
        
        Raises:
            DatabaseError: If deletion fails
        """
        try:
            # Get count before deletion
            count_query = "SELECT COUNT(*) as count FROM sales"
            count_result = self.db_manager.execute_query(count_query)
            count = count_result[0]['count'] if count_result else 0
            
            # Use transaction to ensure atomicity
            with self.db_manager.transaction():
                # Delete all sale items first (foreign key constraint)
                items_query = "DELETE FROM sale_items"
                self.db_manager.execute_command(items_query, auto_commit=False)
                
                # Delete all sales
                sales_query = "DELETE FROM sales"
                self.db_manager.execute_command(sales_query, auto_commit=False)
            
            return count
        except Exception as e:
            raise DatabaseError(f"Failed to delete all sales: {str(e)}", e)
    
    def _row_to_sale_item(self, row: dict) -> SaleItem:
        """
        Convert a database row to a SaleItem object.
        
        Args:
            row: Dictionary representing a sale_item database row
        
        Returns:
            SaleItem object
        """
        return SaleItem(
            sale_item_id=row['sale_item_id'],
            sale_id=row['sale_id'],
            product_id=row['product_id'],
            product_name=row['product_name'],
            quantity=row['quantity'],
            unit_price=Decimal(str(row['unit_price'])),
            unit_cost=Decimal(str(row.get('unit_cost', 0))) if row.get('unit_cost') is not None else None,
            line_total=Decimal(str(row['line_total']))
        )
