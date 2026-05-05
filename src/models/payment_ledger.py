"""Payment Ledger data model for tracking customer payments"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from src.exceptions import ValidationError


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
        
        if self.sale_id is not None and self.sale_id <= 0:
            raise ValidationError("sale_id", "Sale ID must be a positive integer if provided")
        
        if self.notes and len(self.notes) > 500:
            raise ValidationError("notes", "Notes cannot exceed 500 characters")
    
    def __eq__(self, other) -> bool:
        """Compare payment ledger entries for equality"""
        if not isinstance(other, PaymentLedgerEntry):
            return False
        return (
            self.ledger_id == other.ledger_id and
            self.customer_id == other.customer_id and
            self.sale_id == other.sale_id and
            self.amount_paid == other.amount_paid and
            self.received_by == other.received_by
        )
    
    def __repr__(self) -> str:
        return f"PaymentLedgerEntry(id={self.ledger_id}, customer_id={self.customer_id}, amount=${self.amount_paid}, date={self.payment_date})"
