"""Unit tests for ReportingService"""
import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from src.services.reporting_service import ReportingService, SalesSummary, DailyReport, PeriodReport
from src.database.database_manager import DatabaseManager
from src.database.sale_repository import SaleRepository
from src.models.sale import Sale, SaleItem
from src.exceptions import ValidationError


class TestReportingService(unittest.TestCase):
    """Test cases for ReportingService"""
    
    def setUp(self):
        """Set up test database and service"""
        self.db_manager = DatabaseManager(":memory:")
        self.db_manager.initialize_database()
        self.reporting_service = ReportingService(self.db_manager)
        self.sale_repository = SaleRepository(self.db_manager)
        
        # Create a test user (cashier) for foreign key constraint
        self._create_test_user()
        
        # Create test products for foreign key constraint
        self._create_test_products()
        
        # Create test sales
        self._create_test_sales()
    
    def _create_test_user(self):
        """Create a test user for sales"""
        user_query = """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
        """
        self.db_manager.execute_command(user_query, ("test_cashier", "hashed_password", "cashier"))
    
    def _create_test_products(self):
        """Create test products for sale items"""
        product_query = """
            INSERT INTO products (product_id, name, price, quantity, category)
            VALUES (?, ?, ?, ?, ?)
        """
        # Create products that will be referenced in sales
        self.db_manager.execute_command(product_query, (1, "Product A", 10.00, 100, "Category A"))
        self.db_manager.execute_command(product_query, (2, "Product B", 15.00, 100, "Category B"))
        self.db_manager.execute_command(product_query, (3, "Product C", 20.00, 100, "Category C"))
    
    def _create_test_sales(self):
        """Create test sales data"""
        # Sale 1: Today, 2 items
        today = datetime.now()
        items1 = [
            SaleItem(1, "Product A", 2, Decimal("10.00"), Decimal("20.00")),
            SaleItem(2, "Product B", 1, Decimal("15.00"), Decimal("15.00"))
        ]
        sale1 = Sale(
            bill_number="BILL-001",
            cashier_id=1,
            subtotal=Decimal("35.00"),
            tax_amount=Decimal("3.50"),
            total=Decimal("38.50"),
            items=items1,
            sale_date=today
        )
        self.sale1 = self.sale_repository.create(sale1)
        
        # Sale 2: Today, 1 item
        items2 = [
            SaleItem(1, "Product A", 3, Decimal("10.00"), Decimal("30.00"))
        ]
        sale2 = Sale(
            bill_number="BILL-002",
            cashier_id=1,
            subtotal=Decimal("30.00"),
            tax_amount=Decimal("3.00"),
            total=Decimal("33.00"),
            items=items2,
            sale_date=today
        )
        self.sale2 = self.sale_repository.create(sale2)
        
        # Sale 3: Yesterday, 2 items
        yesterday = today - timedelta(days=1)
        items3 = [
            SaleItem(2, "Product B", 2, Decimal("15.00"), Decimal("30.00")),
            SaleItem(3, "Product C", 1, Decimal("20.00"), Decimal("20.00"))
        ]
        sale3 = Sale(
            bill_number="BILL-003",
            cashier_id=1,
            subtotal=Decimal("50.00"),
            tax_amount=Decimal("5.00"),
            total=Decimal("55.00"),
            items=items3,
            sale_date=yesterday
        )
        self.sale3 = self.sale_repository.create(sale3)
        
        # Sale 4: 3 days ago
        three_days_ago = today - timedelta(days=3)
        items4 = [
            SaleItem(1, "Product A", 1, Decimal("10.00"), Decimal("10.00"))
        ]
        sale4 = Sale(
            bill_number="BILL-004",
            cashier_id=1,
            subtotal=Decimal("10.00"),
            tax_amount=Decimal("1.00"),
            total=Decimal("11.00"),
            items=items4,
            sale_date=three_days_ago
        )
        self.sale4 = self.sale_repository.create(sale4)
        
        self.today = today
        self.yesterday = yesterday
        self.three_days_ago = three_days_ago
    
    def test_get_sales_summary_single_day(self):
        """Test getting sales summary for a single day"""
        start = self.today.replace(hour=0, minute=0, second=0, microsecond=0)
        end = self.today.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        summary = self.reporting_service.get_sales_summary(start, end)
        
        self.assertIsInstance(summary, SalesSummary)
        self.assertEqual(summary.total_sales, Decimal("71.50"))  # 38.50 + 33.00
        self.assertEqual(summary.transaction_count, 2)
        self.assertEqual(summary.average_transaction, Decimal("35.75"))
        self.assertEqual(summary.period_start, start)
        self.assertEqual(summary.period_end, end)
    
    def test_get_sales_summary_multiple_days(self):
        """Test getting sales summary for multiple days"""
        start = self.three_days_ago.replace(hour=0, minute=0, second=0, microsecond=0)
        end = self.today.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        summary = self.reporting_service.get_sales_summary(start, end)
        
        self.assertIsInstance(summary, SalesSummary)
        self.assertEqual(summary.total_sales, Decimal("137.50"))  # All 4 sales
        self.assertEqual(summary.transaction_count, 4)
        self.assertEqual(summary.average_transaction, Decimal("34.375"))
    
    def test_get_sales_summary_no_sales(self):
        """Test getting sales summary for period with no sales"""
        start = self.today + timedelta(days=1)
        end = self.today + timedelta(days=2)
        
        summary = self.reporting_service.get_sales_summary(start, end)
        
        self.assertEqual(summary.total_sales, Decimal("0"))
        self.assertEqual(summary.transaction_count, 0)
        self.assertEqual(summary.average_transaction, Decimal("0"))
    
    def test_get_sales_summary_invalid_date_range(self):
        """Test that invalid date range raises ValidationError"""
        start = self.today
        end = self.yesterday
        
        with self.assertRaises(ValidationError) as context:
            self.reporting_service.get_sales_summary(start, end)
        
        self.assertEqual(context.exception.field, "date_range")
    
    def test_get_transaction_history_no_filters(self):
        """Test getting all transaction history without filters"""
        history = self.reporting_service.get_transaction_history()
        
        self.assertEqual(len(history), 4)
        self.assertIsInstance(history[0], Sale)
    
    def test_get_transaction_history_with_date_filter(self):
        """Test getting transaction history with date range filter"""
        start = self.yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        end = self.today.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        filters = {'start_date': start, 'end_date': end}
        history = self.reporting_service.get_transaction_history(filters)
        
        self.assertEqual(len(history), 3)  # Yesterday and today sales
        
        # Verify all sales are within date range
        for sale in history:
            self.assertGreaterEqual(sale.sale_date, start)
            self.assertLessEqual(sale.sale_date, end)
    
    def test_get_transaction_history_partial_filter_raises_error(self):
        """Test that providing only start_date or end_date raises ValidationError"""
        filters = {'start_date': self.today}
        
        with self.assertRaises(ValidationError) as context:
            self.reporting_service.get_transaction_history(filters)
        
        self.assertEqual(context.exception.field, "filters")
    
    def test_get_transaction_details_valid_id(self):
        """Test getting transaction details for valid sale ID"""
        sale = self.reporting_service.get_transaction_details(self.sale1.sale_id)
        
        self.assertIsNotNone(sale)
        self.assertEqual(sale.sale_id, self.sale1.sale_id)
        self.assertEqual(sale.bill_number, "BILL-001")
        self.assertEqual(len(sale.items), 2)
        self.assertEqual(sale.total, Decimal("38.50"))
    
    def test_get_transaction_details_invalid_id(self):
        """Test getting transaction details for non-existent sale ID"""
        sale = self.reporting_service.get_transaction_details(9999)
        
        self.assertIsNone(sale)
    
    def test_get_transaction_details_invalid_sale_id_raises_error(self):
        """Test that invalid sale_id raises ValidationError"""
        with self.assertRaises(ValidationError) as context:
            self.reporting_service.get_transaction_details(0)
        
        self.assertEqual(context.exception.field, "sale_id")
        
        with self.assertRaises(ValidationError):
            self.reporting_service.get_transaction_details(-1)
    
    def test_generate_daily_report(self):
        """Test generating daily report"""
        report = self.reporting_service.generate_daily_report(self.today)
        
        self.assertIsInstance(report, DailyReport)
        self.assertEqual(report.total_revenue, Decimal("71.50"))
        self.assertEqual(report.transaction_count, 2)
        self.assertEqual(len(report.top_products), 2)  # Product A and Product B
        
        # Check top product (Product A: 5 units total)
        top_product = report.top_products[0]
        self.assertEqual(top_product[0], "Product A")  # name
        self.assertEqual(top_product[1], 5)  # quantity (2 + 3)
        self.assertEqual(top_product[2], Decimal("50.00"))  # revenue (20 + 30)
    
    def test_generate_daily_report_no_sales(self):
        """Test generating daily report for day with no sales"""
        future_date = self.today + timedelta(days=10)
        report = self.reporting_service.generate_daily_report(future_date)
        
        self.assertEqual(report.total_revenue, Decimal("0"))
        self.assertEqual(report.transaction_count, 0)
        self.assertEqual(len(report.top_products), 0)
    
    def test_generate_period_report(self):
        """Test generating period report"""
        start = self.three_days_ago.replace(hour=0, minute=0, second=0, microsecond=0)
        end = self.today.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        report = self.reporting_service.generate_period_report(start, end)
        
        self.assertIsInstance(report, PeriodReport)
        self.assertEqual(report.total_revenue, Decimal("137.50"))
        self.assertEqual(report.transaction_count, 4)
        self.assertEqual(report.average_transaction, Decimal("34.375"))
        
        # Check top products
        self.assertGreater(len(report.top_products), 0)
        top_product = report.top_products[0]
        self.assertEqual(top_product[0], "Product A")  # Most revenue
        
        # Check daily breakdown
        self.assertGreater(len(report.daily_breakdown), 0)
        # Should have entries for all days in range
        expected_days = (end.date() - start.date()).days + 1
        self.assertEqual(len(report.daily_breakdown), expected_days)
    
    def test_generate_period_report_daily_breakdown_includes_zero_days(self):
        """Test that daily breakdown includes days with no sales"""
        start = self.three_days_ago.replace(hour=0, minute=0, second=0, microsecond=0)
        end = self.today.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        report = self.reporting_service.generate_period_report(start, end)
        
        # Find a day with no sales (2 days ago)
        two_days_ago_date = (self.today - timedelta(days=2)).date()
        zero_day = None
        for date, revenue, count in report.daily_breakdown:
            if date.date() == two_days_ago_date:
                zero_day = (date, revenue, count)
                break
        
        self.assertIsNotNone(zero_day)
        self.assertEqual(zero_day[1], Decimal("0"))  # revenue
        self.assertEqual(zero_day[2], 0)  # count
    
    def test_generate_period_report_invalid_date_range(self):
        """Test that invalid date range raises ValidationError"""
        start = self.today
        end = self.yesterday
        
        with self.assertRaises(ValidationError) as context:
            self.reporting_service.generate_period_report(start, end)
        
        self.assertEqual(context.exception.field, "date_range")
    
    def test_top_products_sorted_by_revenue(self):
        """Test that top products are sorted by revenue"""
        start = self.yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        end = self.today.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        report = self.reporting_service.generate_period_report(start, end)
        
        # Verify products are sorted by revenue (descending)
        for i in range(len(report.top_products) - 1):
            current_revenue = report.top_products[i][2]
            next_revenue = report.top_products[i + 1][2]
            self.assertGreaterEqual(current_revenue, next_revenue)
    
    def test_sales_summary_repr(self):
        """Test SalesSummary string representation"""
        summary = SalesSummary(
            total_sales=Decimal("100.00"),
            transaction_count=5,
            average_transaction=Decimal("20.00"),
            period_start=self.today,
            period_end=self.today
        )
        
        repr_str = repr(summary)
        self.assertIn("100.00", repr_str)
        self.assertIn("5", repr_str)
        self.assertIn("20.00", repr_str)
    
    def test_daily_report_repr(self):
        """Test DailyReport string representation"""
        report = DailyReport(
            date=self.today,
            total_revenue=Decimal("50.00"),
            transaction_count=3,
            top_products=[]
        )
        
        repr_str = repr(report)
        self.assertIn("50.00", repr_str)
        self.assertIn("3", repr_str)
    
    def test_period_report_repr(self):
        """Test PeriodReport string representation"""
        report = PeriodReport(
            start_date=self.yesterday,
            end_date=self.today,
            total_revenue=Decimal("100.00"),
            transaction_count=5,
            average_transaction=Decimal("20.00"),
            top_products=[],
            daily_breakdown=[]
        )
        
        repr_str = repr(report)
        self.assertIn("100.00", repr_str)
        self.assertIn("5", repr_str)


if __name__ == '__main__':
    unittest.main()
