"""Sale data models"""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from src.exceptions import ValidationError


class SaleItem:
    """Represents an item in a completed sale"""
    
    def __init__(
        self,
        product_id: int,
        product_name: str,
        quantity: int,
        unit_price: Decimal,
        line_total: Decimal,
        sale_item_id: Optional[int] = None,
        sale_id: Optional[int] = None,
        unit_cost: Optional[Decimal] = None
    ):
        self.sale_item_id = sale_item_id
        self.sale_id = sale_id
        self.product_id = product_id
        self.product_name = product_name
        self.quantity = quantity
        self.unit_price = unit_price if isinstance(unit_price, Decimal) else Decimal(str(unit_price))
        self.unit_cost = unit_cost if unit_cost is None or isinstance(unit_cost, Decimal) else Decimal(str(unit_cost))
        self.line_total = line_total if isinstance(line_total, Decimal) else Decimal(str(line_total))
    
    def get_profit_per_item(self) -> Decimal:
        """Calculate profit per item."""
        if self.unit_cost is None:
            return Decimal("0")
        return self.unit_price - self.unit_cost
    
    def get_line_profit(self) -> Decimal:
        """Calculate total profit for this line item."""
        return self.get_profit_per_item() * self.quantity
    
    def validate(self) -> None:
        """Validate sale item data"""
        if self.product_id is None or self.product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        if not self.product_name or not self.product_name.strip():
            raise ValidationError("product_name", "Product name cannot be empty")
        
        if self.quantity <= 0:
            raise ValidationError("quantity", "Quantity must be greater than zero")
        
        if self.unit_price <= 0:
            raise ValidationError("unit_price", "Unit price must be greater than zero")
        
        if self.line_total <= 0:
            raise ValidationError("line_total", "Line total must be greater than zero")
        
        # Verify line total calculation
        expected_total = self.unit_price * self.quantity
        if abs(self.line_total - expected_total) > Decimal("0.01"):
            raise ValidationError("line_total", "Line total does not match quantity * unit_price")
    
    def __eq__(self, other) -> bool:
        """Compare sale items for equality"""
        if not isinstance(other, SaleItem):
            return False
        return (
            self.sale_item_id == other.sale_item_id and
            self.sale_id == other.sale_id and
            self.product_id == other.product_id and
            self.product_name == other.product_name and
            self.quantity == other.quantity and
            self.unit_price == other.unit_price and
            self.line_total == other.line_total
        )
    
    def __repr__(self) -> str:
        return f"SaleItem(id={self.sale_item_id}, product='{self.product_name}', qty={self.quantity}, total={self.line_total})"


class Sale:
    """Represents a completed sale transaction"""
    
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
        self.sale_id = sale_id
        self.bill_number = bill_number
        self.cashier_id = cashier_id
        self.subtotal = subtotal if isinstance(subtotal, Decimal) else Decimal(str(subtotal))
        self.tax_amount = tax_amount if isinstance(tax_amount, Decimal) else Decimal(str(tax_amount))
        self.total = total if isinstance(total, Decimal) else Decimal(str(total))
        self.items = items
        self.customer_name = customer_name
        self.payment_type = payment_type
        self.sale_date = sale_date or datetime.now()
        
        # Credit sale fields
        self.customer_id = customer_id
        self.amount_paid = amount_paid if amount_paid is None or isinstance(amount_paid, Decimal) else Decimal(str(amount_paid))
        self.amount_due = amount_due if isinstance(amount_due, Decimal) else Decimal(str(amount_due))
        self.payment_status = payment_status
        
        # Auto-set amount_paid to total if not specified (backward compatibility)
        if self.amount_paid is None:
            self.amount_paid = self.total
    
    def get_total_profit(self) -> Decimal:
        """Calculate total profit for this sale."""
        return sum(item.get_line_profit() for item in self.items)
    
    def get_profit_margin(self) -> Decimal:
        """Calculate profit margin percentage for this sale."""
        if self.total == 0:
            return Decimal("0")
        profit = self.get_total_profit()
        return (profit / self.total) * 100
    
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
    
    def validate(self) -> None:
        """Validate sale data"""
        if not self.bill_number or not self.bill_number.strip():
            raise ValidationError("bill_number", "Bill number cannot be empty")
        
        if self.cashier_id is None or self.cashier_id <= 0:
            raise ValidationError("cashier_id", "Cashier ID must be a positive integer")
        
        if not self.items:
            raise ValidationError("items", "Sale must contain at least one item")
        
        if self.subtotal <= 0:
            raise ValidationError("subtotal", "Subtotal must be greater than zero")
        
        if self.tax_amount < 0:
            raise ValidationError("tax_amount", "Tax amount cannot be negative")
        
        if self.total <= 0:
            raise ValidationError("total", "Total must be greater than zero")
        
        if not self.customer_name or not self.customer_name.strip():
            raise ValidationError("customer_name", "Customer name cannot be empty")
        
        if not self.payment_type or not self.payment_type.strip():
            raise ValidationError("payment_type", "Payment type cannot be empty")
        
        # Validate credit sale fields
        if self.amount_paid < 0:
            raise ValidationError("amount_paid", "Amount paid cannot be negative")
        
        if self.amount_paid > self.total:
            raise ValidationError("amount_paid", "Amount paid cannot exceed total")
        
        if self.amount_due < 0:
            raise ValidationError("amount_due", "Amount due cannot be negative")
        
        if self.payment_status not in ['Paid', 'Partial', 'Unpaid']:
            raise ValidationError("payment_status", "Payment status must be 'Paid', 'Partial', or 'Unpaid'")
        
        # Validate customer_id for credit sales
        if self.amount_due > 0 and self.customer_id is None:
            raise ValidationError("customer_id", "Customer ID is required for credit sales")
        
        # Validate all items
        for item in self.items:
            item.validate()
        
        # Verify subtotal calculation
        calculated_subtotal = sum(item.line_total for item in self.items)
        if abs(self.subtotal - calculated_subtotal) > Decimal("0.01"):
            raise ValidationError("subtotal", "Subtotal does not match sum of item totals")
        
        # Verify total calculation
        expected_total = self.subtotal + self.tax_amount
        if abs(self.total - expected_total) > Decimal("0.01"):
            raise ValidationError("total", "Total does not match subtotal + tax_amount")
        
        # Verify amount_due calculation
        expected_due = self.total - self.amount_paid
        if abs(self.amount_due - expected_due) > Decimal("0.01"):
            raise ValidationError("amount_due", "Amount due does not match total - amount_paid")
    
    def __eq__(self, other) -> bool:
        """Compare sales for equality"""
        if not isinstance(other, Sale):
            return False
        return (
            self.sale_id == other.sale_id and
            self.bill_number == other.bill_number and
            self.cashier_id == other.cashier_id and
            self.subtotal == other.subtotal and
            self.tax_amount == other.tax_amount and
            self.total == other.total and
            self.items == other.items
        )
    
    def __repr__(self) -> str:
        return f"Sale(id={self.sale_id}, bill='{self.bill_number}', items={len(self.items)}, total={self.total})"
