"""Customer data model for credit/ledger management"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from src.exceptions import ValidationError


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
        
        if len(self.name) > 100:
            raise ValidationError("name", "Customer name cannot exceed 100 characters")
        
        if not self.phone or not self.phone.strip():
            raise ValidationError("phone", "Phone number cannot be empty")
        
        if len(self.phone) > 20:
            raise ValidationError("phone", "Phone number cannot exceed 20 characters")
        
        if self.email and len(self.email) > 100:
            raise ValidationError("email", "Email cannot exceed 100 characters")
        
        if self.total_balance_due < 0:
            raise ValidationError("total_balance_due", "Balance cannot be negative")
    
    def has_outstanding_balance(self) -> bool:
        """Check if customer has any outstanding balance"""
        return self.total_balance_due > Decimal("0.00")
    
    def __eq__(self, other) -> bool:
        """Compare customers for equality"""
        if not isinstance(other, Customer):
            return False
        return (
            self.customer_id == other.customer_id and
            self.name == other.name and
            self.phone == other.phone and
            self.email == other.email and
            self.total_balance_due == other.total_balance_due
        )
    
    def __repr__(self) -> str:
        return f"Customer(id={self.customer_id}, name='{self.name}', phone='{self.phone}', balance=${self.total_balance_due})"
