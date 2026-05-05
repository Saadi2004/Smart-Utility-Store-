"""Bill formatting service for generating formatted receipts."""
from decimal import Decimal
from datetime import datetime
from typing import Optional

from src.models.sale import Sale
from src.config import Config


class BillFormatter:
    """Formats sales bills/receipts with store information."""
    
    def __init__(self, config: Config):
        """Initialize the bill formatter.
        
        Args:
            config: Application configuration with store information
        """
        self.config = config
        self.width = 50  # Character width of the bill
    
    def format_bill(self, sale: Sale) -> str:
        """Format a sale as a printable bill/receipt.
        
        Args:
            sale: Sale instance to format
        
        Returns:
            Formatted bill as string
        """
        lines = []
        
        # Header section
        lines.extend(self._format_header())
        
        # Store information
        lines.extend(self._format_store_info())
        
        # Transaction details
        lines.extend(self._format_transaction_details(sale))
        
        # Items section
        lines.extend(self._format_items(sale))
        
        # Totals section
        lines.extend(self._format_totals(sale))
        
        # Credit sale information (if applicable)
        if sale.is_credit_sale():
            lines.extend(self._format_credit_info(sale))
        
        # Footer
        lines.extend(self._format_footer())
        
        return "\n".join(lines)
    
    def _format_header(self) -> list:
        """Format the bill header."""
        lines = []
        lines.append("")
        lines.append("╔" + "═" * (self.width - 2) + "╗")
        
        # Center the store name
        store_name = self.config.store_name.upper()
        padding = (self.width - 2 - len(store_name)) // 2
        lines.append("║" + " " * padding + store_name + " " * (self.width - 2 - padding - len(store_name)) + "║")
        
        lines.append("╚" + "═" * (self.width - 2) + "╝")
        return lines
    
    def _format_store_info(self) -> list:
        """Format store contact information."""
        lines = []
        
        if self.config.store_address:
            lines.append(self._center_text(self.config.store_address))
        
        if self.config.store_phone:
            lines.append(self._center_text(f"☎ {self.config.store_phone}"))
        
        if self.config.store_email:
            lines.append(self._center_text(f"✉ {self.config.store_email}"))
        
        if lines:
            lines.append("")
            lines.append("─" * self.width)
        
        return lines
    
    def _format_transaction_details(self, sale: Sale) -> list:
        """Format transaction details (bill number, date, cashier, customer, payment)."""
        lines = []
        lines.append("")
        lines.append(f"Invoice #: {sale.bill_number}")
        lines.append(f"Date/Time: {sale.sale_date.strftime('%d-%b-%Y %I:%M %p')}")
        lines.append(f"Cashier  : {sale.cashier_id}")
        lines.append(f"Customer : {sale.customer_name}")
        lines.append(f"Payment  : {sale.payment_type}")
        lines.append("")
        lines.append("═" * self.width)
        lines.append("")
        
        return lines
    
    def _format_items(self, sale: Sale) -> list:
        """Format itemized product list."""
        lines = []
        
        # Column headers with better formatting
        lines.append(f"{'ITEM':<23} {'QTY':>4}  {'PRICE':>9}  {'AMOUNT':>9}")
        lines.append("─" * self.width)
        
        # Items
        for item in sale.items:
            # Truncate long product names
            product_name = item.product_name[:23]
            
            lines.append(
                f"{product_name:<23} "
                f"{item.quantity:>4}  "
                f"Rs {item.unit_price:>7.2f}  "
                f"Rs {item.line_total:>7.2f}"
            )
        
        lines.append("─" * self.width)
        lines.append("")
        
        return lines
    
    def _format_totals(self, sale: Sale) -> list:
        """Format totals section (subtotal, tax, total, payment info)."""
        lines = []
        
        lines.append(f"{'Subtotal':<39} Rs {sale.subtotal:>8.2f}")
        lines.append(f"{'Tax (0%)':<39} Rs {sale.tax_amount:>8.2f}")
        lines.append("─" * self.width)
        lines.append(f"{'TOTAL':<39} Rs {sale.total:>8.2f}")
        lines.append("═" * self.width)
        
        # Add payment status for credit sales
        if sale.is_credit_sale():
            lines.append("")
            lines.append(f"{'Payment Status':<39} {sale.payment_status}")
            lines.append(f"{'Amount Paid':<39} Rs {sale.amount_paid:>8.2f}")
            lines.append(f"{'Amount Due':<39} Rs {sale.amount_due:>8.2f}")
            lines.append("─" * self.width)
        elif sale.is_fully_paid():
            lines.append("")
            lines.append(self._center_text("✓ PAID IN FULL"))
            lines.append("─" * self.width)
        
        lines.append("")
        
        return lines
    
    def _format_credit_info(self, sale: Sale) -> list:
        """Format credit sale information."""
        lines = []
        
        lines.append("┌" + "─" * (self.width - 2) + "┐")
        lines.append("│" + self._center_text("CREDIT SALE INFORMATION")[1:-1] + "│")
        lines.append("└" + "─" * (self.width - 2) + "┘")
        lines.append(f"Customer      : {sale.customer_name}")
        lines.append(f"Balance Due   : Rs {sale.amount_due:.2f}")
        lines.append("")
        lines.append(self._center_text("⚠ Please settle your balance soon"))
        lines.append("")
        
        return lines
    
    def _format_footer(self) -> list:
        """Format bill footer."""
        lines = []
        
        lines.append(self._center_text("★ Thank you for your purchase! ★"))
        lines.append(self._center_text("Please visit us again"))
        lines.append("")
        lines.append(self._center_text("─ Have a great day! ─"))
        lines.append("")
        
        return lines
    
    def _center_text(self, text: str) -> str:
        """Center text within the bill width.
        
        Args:
            text: Text to center
        
        Returns:
            Centered text with padding
        """
        if len(text) >= self.width:
            return text
        
        padding = (self.width - len(text)) // 2
        return " " * padding + text
