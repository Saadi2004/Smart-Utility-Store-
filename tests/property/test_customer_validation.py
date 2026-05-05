"""Property-based tests for Customer validation"""
import pytest
from hypothesis import given, strategies as st
from decimal import Decimal
from src.models.customer import Customer
from src.exceptions import ValidationError


# Property 9: Customer validation rejects empty required fields
# Validates: Requirements 1.4
@given(
    name=st.one_of(
        st.just(""),
        st.just("   "),
        st.just("\t"),
        st.just("\n"),
        st.text(min_size=0, max_size=0),
    ),
    phone=st.text(min_size=1, max_size=20)
)
def test_customer_validation_rejects_empty_name(name, phone):
    """
    Property 9: Customer validation rejects empty required fields (name)
    
    For any customer creation attempt with empty or whitespace-only name,
    the system should reject the creation with a validation error.
    
    Validates: Requirements 1.4
    """
    customer = Customer(name=name, phone=phone)
    
    with pytest.raises(ValidationError) as exc_info:
        customer.validate()
    
    assert exc_info.value.field == "name"
    assert "cannot be empty" in exc_info.value.message.lower()


@given(
    name=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
    phone=st.one_of(
        st.just(""),
        st.just("   "),
        st.just("\t"),
        st.just("\n"),
        st.text(min_size=0, max_size=0),
    )
)
def test_customer_validation_rejects_empty_phone(name, phone):
    """
    Property 9: Customer validation rejects empty required fields (phone)
    
    For any customer creation attempt with empty or whitespace-only phone,
    the system should reject the creation with a validation error.
    
    Validates: Requirements 1.4
    """
    customer = Customer(name=name, phone=phone)
    
    with pytest.raises(ValidationError) as exc_info:
        customer.validate()
    
    assert exc_info.value.field == "phone"
    assert "cannot be empty" in exc_info.value.message.lower()


@given(
    name=st.one_of(
        st.just(""),
        st.just("   "),
        st.text(min_size=0, max_size=0),
    ),
    phone=st.one_of(
        st.just(""),
        st.just("   "),
        st.text(min_size=0, max_size=0),
    )
)
def test_customer_validation_rejects_both_empty(name, phone):
    """
    Property 9: Customer validation rejects empty required fields (both)
    
    For any customer creation attempt with both name and phone empty or whitespace-only,
    the system should reject the creation with a validation error.
    
    Validates: Requirements 1.4
    """
    customer = Customer(name=name, phone=phone)
    
    with pytest.raises(ValidationError) as exc_info:
        customer.validate()
    
    # Should fail on name first (based on validate() method order)
    assert exc_info.value.field in ["name", "phone"]
    assert "cannot be empty" in exc_info.value.message.lower()
