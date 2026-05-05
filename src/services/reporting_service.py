"""Reporting service for sales analysis and report generation"""
from typing import List, Optional, Dict, Tuple
from datetime import datetime, timedelta
from decimal import Decimal
from collections import Counter
from src.models.sale import Sale
from src.database.sale_repository import SaleRepository
from src.database.database_manager import DatabaseManager
from src.exceptions import ValidationError, DatabaseError


class SalesSummary:
    """Summary of sales for a given period"""
    
    def __init__(
        self,
        total_sales: Decimal,
        transaction_count: int,
        average_transaction: Decimal,
        period_start: datetime,
        period_end: datetime
    ):
        self.total_sales = total_sales
        self.transaction_count = transaction_count
        self.average_transaction = average_transaction
        self.period_start = period_start
        self.period_end = period_end
    
    def __repr__(self) -> str:
        return (f"SalesSummary(total={self.total_sales}, "
                f"count={self.transaction_count}, "
                f"avg={self.average_transaction})")


class DailyReport:
    """Daily sales report with detailed metrics"""
    
    def __init__(
        self,
        date: datetime,
        total_revenue: Decimal,
        transaction_count: int,
        top_products: List[Tuple[str, int, Decimal]]
    ):
        self.date = date
        self.total_revenue = total_revenue
        self.transaction_count = transaction_count
        self.top_products = top_products  # List of (product_name, quantity_sold, revenue)
    
    def __repr__(self) -> str:
        return (f"DailyReport(date={self.date.date()}, "
                f"revenue={self.total_revenue}, "
                f"transactions={self.transaction_count})")


class PeriodReport:
    """Report for a custom date range"""
    
    def __init__(
        self,
        start_date: datetime,
        end_date: datetime,
        total_revenue: Decimal,
        transaction_count: int,
        average_transaction: Decimal,
        top_products: List[Tuple[str, int, Decimal]],
        daily_breakdown: List[Tuple[datetime, Decimal, int]]
    ):
        self.start_date = start_date
        self.end_date = end_date
        self.total_revenue = total_revenue
        self.transaction_count = transaction_count
        self.average_transaction = average_transaction
        self.top_products = top_products  # List of (product_name, quantity_sold, revenue)
        self.daily_breakdown = daily_breakdown  # List of (date, revenue, transaction_count)
    
    def __repr__(self) -> str:
        return (f"PeriodReport({self.start_date.date()} to {self.end_date.date()}, "
                f"revenue={self.total_revenue}, "
                f"transactions={self.transaction_count})")


class ReportingService:
    """Service for generating sales reports and analytics"""
    
    def __init__(self, db_manager: DatabaseManager, customer_service=None):
        """
        Initialize the ReportingService.
        
        Args:
            db_manager: DatabaseManager instance for database operations
            customer_service: Optional CustomerService for credit sales reporting
        """
        self.db_manager = db_manager
        self.sale_repository = SaleRepository(db_manager)
        self.customer_service = customer_service
    
    def get_sales_summary(self, start_date: datetime, end_date: datetime) -> Dict:
        """
        Get sales summary for a specified period with credit sales metrics.
        
        Args:
            start_date: Start of the period (inclusive)
            end_date: End of the period (inclusive)
        
        Returns:
            Dictionary with sales summary including:
            - total_sales: Total sales amount
            - transaction_count: Number of transactions
            - average_transaction: Average transaction amount
            - period_start: Start date
            - period_end: End date
            - payment_status_breakdown: Count by payment status
            - total_outstanding_credit: Total outstanding credit (if customer_service available)
            - num_customers_with_balance: Number of customers with balance (if customer_service available)
        
        Raises:
            ValidationError: If date range is invalid
            DatabaseError: If query fails
        
        Requirements: 7.1, 10.1, 10.2
        """
        self._validate_date_range(start_date, end_date)
        
        sales = self.sale_repository.get_by_date_range(start_date, end_date)
        
        total_sales = sum(sale.total for sale in sales)
        transaction_count = len(sales)
        average_transaction = total_sales / transaction_count if transaction_count > 0 else Decimal("0")
        
        # Calculate payment status breakdown
        payment_status_breakdown = {
            'Paid': 0,
            'Partial': 0,
            'Unpaid': 0
        }
        
        for sale in sales:
            status = sale.payment_status
            if status in payment_status_breakdown:
                payment_status_breakdown[status] += 1
        
        result = {
            'total_sales': total_sales,
            'transaction_count': transaction_count,
            'average_transaction': average_transaction,
            'period_start': start_date,
            'period_end': end_date,
            'payment_status_breakdown': payment_status_breakdown
        }
        
        # Add credit sales metrics if customer_service is available
        if self.customer_service:
            result['total_outstanding_credit'] = self.customer_service.get_total_outstanding_credit()
            result['num_customers_with_balance'] = len(self.customer_service.get_customers_with_outstanding_balance())
        
        return result
    
    def get_transaction_history(self, start_date=None, end_date=None) -> List[Sale]:
        """
        Get transaction history with optional date filtering.
        
        Args:
            start_date: Optional start date for filtering
            end_date: Optional end date for filtering
        
        Returns:
            List of Sale objects matching the filters
        
        Raises:
            ValidationError: If filters are invalid
            DatabaseError: If query fails
        
        Requirements: 7.2, 7.4
        """
        if start_date and end_date:
            self._validate_date_range(start_date, end_date)
            return self.sale_repository.get_by_date_range(start_date, end_date)
        elif start_date or end_date:
            raise ValidationError("filters", "Both start_date and end_date must be provided")
        else:
            return self.sale_repository.get_all()
    
    def get_transaction_details(self, identifier) -> Optional[Sale]:
        """
        Get complete details for a specific transaction.
        
        Args:
            identifier: Either sale_id (int) or bill_number (str) of the sale to retrieve
        
        Returns:
            Sale object with all items, or None if not found
        
        Raises:
            ValidationError: If identifier is invalid
            DatabaseError: If query fails
        
        Requirements: 7.3
        """
        if identifier is None:
            raise ValidationError("identifier", "Sale identifier cannot be None")
        
        # Check if identifier is an integer (sale_id) or string (bill_number)
        if isinstance(identifier, int):
            if identifier <= 0:
                raise ValidationError("sale_id", "Sale ID must be a positive integer")
            return self.sale_repository.get_by_id(identifier)
        elif isinstance(identifier, str):
            if not identifier.strip():
                raise ValidationError("bill_number", "Bill number cannot be empty")
            return self.sale_repository.get_by_bill_number(identifier)
        else:
            raise ValidationError("identifier", "Identifier must be either an integer (sale_id) or string (bill_number)")
    
    def generate_daily_report(self, date: datetime) -> DailyReport:
        """
        Generate a detailed report for a specific day.
        
        Args:
            date: The date to generate the report for
        
        Returns:
            DailyReport with revenue, transaction count, and top products
        
        Raises:
            DatabaseError: If query fails
        
        Requirements: 7.5
        """
        # Set time to start and end of day
        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        sales = self.sale_repository.get_by_date_range(start_of_day, end_of_day)
        
        total_revenue = sum(sale.total for sale in sales)
        transaction_count = len(sales)
        
        # Calculate top products
        top_products = self._calculate_top_products(sales)
        
        return DailyReport(
            date=date,
            total_revenue=total_revenue,
            transaction_count=transaction_count,
            top_products=top_products
        )
    
    def generate_period_report(self, start_date: datetime, end_date: datetime) -> PeriodReport:
        """
        Generate a comprehensive report for a custom date range.
        
        Args:
            start_date: Start of the period (inclusive)
            end_date: End of the period (inclusive)
        
        Returns:
            PeriodReport with detailed metrics and daily breakdown
        
        Raises:
            ValidationError: If date range is invalid
            DatabaseError: If query fails
        
        Requirements: 7.5
        """
        self._validate_date_range(start_date, end_date)
        
        sales = self.sale_repository.get_by_date_range(start_date, end_date)
        
        total_revenue = sum(sale.total for sale in sales)
        transaction_count = len(sales)
        average_transaction = total_revenue / transaction_count if transaction_count > 0 else Decimal("0")
        
        # Calculate top products
        top_products = self._calculate_top_products(sales)
        
        # Calculate daily breakdown
        daily_breakdown = self._calculate_daily_breakdown(sales, start_date, end_date)
        
        return PeriodReport(
            start_date=start_date,
            end_date=end_date,
            total_revenue=total_revenue,
            transaction_count=transaction_count,
            average_transaction=average_transaction,
            top_products=top_products,
            daily_breakdown=daily_breakdown
        )
    
    def _validate_date_range(self, start_date: datetime, end_date: datetime) -> None:
        """
        Validate that the date range is valid.
        
        Args:
            start_date: Start of the period
            end_date: End of the period
        
        Raises:
            ValidationError: If date range is invalid
        """
        if start_date is None:
            raise ValidationError("start_date", "Start date cannot be None")
        
        if end_date is None:
            raise ValidationError("end_date", "End date cannot be None")
        
        if start_date > end_date:
            raise ValidationError("date_range", "Start date must be before or equal to end date")
    
    def _calculate_top_products(self, sales: List[Sale], limit: int = 10) -> List[Tuple[str, int, Decimal]]:
        """
        Calculate top-selling products from a list of sales.
        
        Args:
            sales: List of Sale objects
            limit: Maximum number of products to return
        
        Returns:
            List of tuples (product_name, quantity_sold, total_revenue)
        """
        # Aggregate product data
        product_data = {}  # product_name -> (quantity, revenue)
        
        for sale in sales:
            for item in sale.items:
                if item.product_name in product_data:
                    qty, rev = product_data[item.product_name]
                    product_data[item.product_name] = (qty + item.quantity, rev + item.line_total)
                else:
                    product_data[item.product_name] = (item.quantity, item.line_total)
        
        # Sort by revenue (descending)
        sorted_products = sorted(
            product_data.items(),
            key=lambda x: x[1][1],  # Sort by revenue
            reverse=True
        )
        
        # Return top products as list of tuples
        return [(name, qty, rev) for name, (qty, rev) in sorted_products[:limit]]
    
    def _calculate_daily_breakdown(
        self,
        sales: List[Sale],
        start_date: datetime,
        end_date: datetime
    ) -> List[Tuple[datetime, Decimal, int]]:
        """
        Calculate daily breakdown of sales.
        
        Args:
            sales: List of Sale objects
            start_date: Start of the period
            end_date: End of the period
        
        Returns:
            List of tuples (date, revenue, transaction_count) for each day
        """
        # Group sales by date
        daily_data = {}  # date -> (revenue, count)
        
        for sale in sales:
            sale_date = sale.sale_date.date()
            if sale_date in daily_data:
                rev, count = daily_data[sale_date]
                daily_data[sale_date] = (rev + sale.total, count + 1)
            else:
                daily_data[sale_date] = (sale.total, 1)
        
        # Create list with all dates in range (including days with no sales)
        current_date = start_date.date()
        end = end_date.date()
        breakdown = []
        
        while current_date <= end:
            if current_date in daily_data:
                rev, count = daily_data[current_date]
                breakdown.append((datetime.combine(current_date, datetime.min.time()), rev, count))
            else:
                breakdown.append((datetime.combine(current_date, datetime.min.time()), Decimal("0"), 0))
            
            current_date += timedelta(days=1)
        
        return breakdown
    
    def get_product_performance(
        self,
        start_date: datetime,
        end_date: datetime,
        limit: int = 10
    ) -> Dict[str, List[Tuple[str, int, Decimal, Decimal]]]:
        """
        Get product performance analytics for a date range.
        
        Returns both best-selling and least-selling products based on:
        - Quantity sold
        - Revenue generated
        
        Args:
            start_date: Start of the period (inclusive)
            end_date: End of the period (inclusive)
            limit: Number of products to return for each category (default: 10)
        
        Returns:
            Dictionary with keys:
            - 'best_by_quantity': Top products by quantity sold
            - 'worst_by_quantity': Bottom products by quantity sold
            - 'best_by_revenue': Top products by revenue
            - 'worst_by_revenue': Bottom products by revenue
            
            Each value is a list of tuples: (product_name, quantity_sold, revenue, profit)
        
        Raises:
            ValidationError: If date range is invalid
            DatabaseError: If query fails
        """
        self._validate_date_range(start_date, end_date)
        
        sales = self.sale_repository.get_by_date_range(start_date, end_date)
        
        # Aggregate product data
        product_data = {}  # product_name -> {'quantity': int, 'revenue': Decimal, 'profit': Decimal}
        
        for sale in sales:
            for item in sale.items:
                if item.product_name not in product_data:
                    product_data[item.product_name] = {
                        'quantity': 0,
                        'revenue': Decimal('0'),
                        'profit': Decimal('0')
                    }
                
                product_data[item.product_name]['quantity'] += item.quantity
                product_data[item.product_name]['revenue'] += item.line_total
                product_data[item.product_name]['profit'] += item.get_line_profit()
        
        # Convert to list of tuples for sorting
        products_list = [
            (name, data['quantity'], data['revenue'], data['profit'])
            for name, data in product_data.items()
        ]
        
        # Sort by quantity (descending for best, ascending for worst)
        by_quantity = sorted(products_list, key=lambda x: x[1], reverse=True)
        best_by_quantity = by_quantity[:limit]
        worst_by_quantity = by_quantity[-limit:][::-1]  # Reverse to show lowest first
        
        # Sort by revenue (descending for best, ascending for worst)
        by_revenue = sorted(products_list, key=lambda x: x[2], reverse=True)
        best_by_revenue = by_revenue[:limit]
        worst_by_revenue = by_revenue[-limit:][::-1]  # Reverse to show lowest first
        
        return {
            'best_by_quantity': best_by_quantity,
            'worst_by_quantity': worst_by_quantity,
            'best_by_revenue': best_by_revenue,
            'worst_by_revenue': worst_by_revenue
        }

    
    def get_credit_sales_report(self, start_date: datetime, end_date: datetime) -> Dict:
        """
        Get comprehensive credit sales report for a date range.
        
        Args:
            start_date: Start of the period (inclusive)
            end_date: End of the period (inclusive)
        
        Returns:
            Dictionary with credit sales metrics:
            - 'total_credit_sales': Total amount of credit sales
            - 'total_payments_received': Total payments received
            - 'current_outstanding': Current outstanding balance
            - 'num_customers_with_balance': Number of customers with outstanding balance
            - 'customers_with_balance': List of customers with balances
            - 'credit_sales_count': Number of credit sales transactions
            - 'payment_count': Number of payment transactions
        
        Raises:
            ValidationError: If date range is invalid or customer_service not available
        
        Requirements: 10.1-10.4
        """
        self._validate_date_range(start_date, end_date)
        
        if not self.customer_service:
            raise ValidationError("customer_service", "CustomerService is required for credit sales reporting")
        
        # Get credit sales summary from CustomerService
        summary = self.customer_service.get_credit_sales_summary(start_date, end_date)
        
        # Get customers with outstanding balances
        customers_with_balance = self.customer_service.get_customers_with_outstanding_balance()
        
        # Get credit sales count (sales with amount_due > 0)
        all_sales = self.sale_repository.get_by_date_range(start_date, end_date)
        credit_sales = [s for s in all_sales if s.amount_due > 0]
        
        return {
            'total_credit_sales': summary['total_credit_sales'],
            'total_payments_received': summary['total_payments_received'],
            'current_outstanding': summary['outstanding_balance'],
            'num_customers_with_balance': summary['num_customers_with_balance'],
            'customers_with_balance': customers_with_balance,
            'credit_sales_count': len(credit_sales),
            'payment_count': len(self.customer_service.customer_repository.get_payments_by_date_range(start_date, end_date))
        }
    
    def get_sales_by_payment_status(
        self,
        start_date: datetime,
        end_date: datetime,
        payment_status: Optional[str] = None
    ) -> List[Sale]:
        """
        Get sales filtered by payment status.
        
        Args:
            start_date: Start of the period (inclusive)
            end_date: End of the period (inclusive)
            payment_status: Optional filter ('Paid', 'Partial', 'Unpaid', or None for all)
        
        Returns:
            List of Sale objects matching the filters
        
        Raises:
            ValidationError: If date range or payment_status is invalid
        
        Requirements: 10.6
        """
        self._validate_date_range(start_date, end_date)
        
        if payment_status and payment_status not in ['Paid', 'Partial', 'Unpaid']:
            raise ValidationError("payment_status", "Payment status must be 'Paid', 'Partial', or 'Unpaid'")
        
        sales = self.sale_repository.get_by_date_range(start_date, end_date)
        
        if payment_status:
            sales = [s for s in sales if s.payment_status == payment_status]
        
        return sales

    
    def get_itemized_sales_data(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """
        Get detailed itemized sales data for export.
        
        Returns a list of dictionaries, one per line item sold, with complete details
        for analysis and reporting.
        
        Args:
            start_date: Start of the period (inclusive)
            end_date: End of the period (inclusive)
        
        Returns:
            List of dictionaries with keys:
            - bill_number: Bill/invoice number
            - sale_date: Date and time of sale
            - sale_time: Time of sale (formatted)
            - customer_name: Customer name
            - payment_type: Payment method used
            - payment_status: Payment status (Paid/Partial/Unpaid)
            - product_name: Name of the product
            - category: Product category (if available)
            - quantity: Quantity sold
            - unit_cost: Cost price per unit
            - unit_price: Selling price per unit
            - line_total: Total for this line (quantity × unit_price)
            - line_cost: Total cost for this line (quantity × unit_cost)
            - line_profit: Profit for this line (line_total - line_cost)
            - profit_margin: Profit margin percentage
            - cashier_id: ID of cashier who made the sale
        
        Raises:
            ValidationError: If date range is invalid
            DatabaseError: If query fails
        """
        self._validate_date_range(start_date, end_date)
        
        sales = self.sale_repository.get_by_date_range(start_date, end_date)
        
        itemized_data = []
        
        for sale in sales:
            for item in sale.items:
                # Calculate line-level metrics
                line_cost = (item.unit_cost * item.quantity) if item.unit_cost else Decimal('0')
                line_profit = item.get_line_profit()
                profit_margin = (line_profit / item.line_total * 100) if item.line_total > 0 else Decimal('0')
                
                itemized_data.append({
                    'bill_number': sale.bill_number,
                    'sale_date': sale.sale_date.strftime('%Y-%m-%d'),
                    'sale_time': sale.sale_date.strftime('%H:%M:%S'),
                    'customer_name': sale.customer_name,
                    'payment_type': sale.payment_type,
                    'payment_status': sale.payment_status,
                    'product_name': item.product_name,
                    'quantity': item.quantity,
                    'unit_cost': float(item.unit_cost) if item.unit_cost else 0.0,
                    'unit_price': float(item.unit_price),
                    'line_total': float(item.line_total),
                    'line_cost': float(line_cost),
                    'line_profit': float(line_profit),
                    'profit_margin': float(profit_margin),
                    'cashier_id': sale.cashier_id
                })
        
        return itemized_data

    def get_sales_summary_data(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """
        Get sale-level summary data for export (one row per sale/bill).

        Returns a list of dictionaries, one per sale, with aggregated totals.

        Args:
            start_date: Start of the period (inclusive)
            end_date: End of the period (inclusive)

        Returns:
            List of dictionaries with keys:
            - bill_number: Bill/invoice number
            - sale_date: Date of sale
            - sale_time: Time of sale (formatted)
            - customer_name: Customer name
            - payment_type: Payment method used
            - payment_status: Payment status (Paid/Partial/Unpaid)
            - total_items: Total number of items in the sale
            - total_quantity: Total quantity of all items
            - total_cost: Total cost of all items
            - total_revenue: Total revenue (sale total)
            - total_profit: Total profit
            - profit_margin: Overall profit margin percentage
            - amount_paid: Amount paid by customer
            - amount_due: Amount still due
            - cashier_id: ID of cashier who made the sale

        Raises:
            ValidationError: If date range is invalid
            DatabaseError: If query fails
        """
        self._validate_date_range(start_date, end_date)

        sales = self.sale_repository.get_by_date_range(start_date, end_date)

        summary_data = []

        for sale in sales:
            # Calculate aggregated metrics
            total_items = len(sale.items)
            total_quantity = sum(item.quantity for item in sale.items)
            total_cost = sum((item.unit_cost * item.quantity) if item.unit_cost else Decimal('0') for item in sale.items)
            total_profit = sale.get_total_profit()
            profit_margin = (total_profit / sale.total * 100) if sale.total > 0 else Decimal('0')

            summary_data.append({
                'bill_number': sale.bill_number,
                'sale_date': sale.sale_date.strftime('%Y-%m-%d'),
                'sale_time': sale.sale_date.strftime('%H:%M:%S'),
                'customer_name': sale.customer_name,
                'payment_type': sale.payment_type,
                'payment_status': sale.payment_status,
                'total_items': total_items,
                'total_quantity': total_quantity,
                'total_cost': float(total_cost),
                'total_revenue': float(sale.total),
                'total_profit': float(total_profit),
                'profit_margin': float(profit_margin),
                'amount_paid': float(sale.amount_paid),
                'amount_due': float(sale.amount_due),
                'cashier_id': sale.cashier_id
            })

        return summary_data



