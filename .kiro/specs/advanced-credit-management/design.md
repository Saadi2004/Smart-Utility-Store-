# Design Document: Advanced Credit Management

## Overview

This design document outlines the enhancement of the existing customer credit ledger system with two major features: **Credit Limits with Automatic Enforcement** and **Collection Workflow with Automated Reminders**. The system will integrate seamlessly with the existing customer service, ledger views, and reporting infrastructure while adding sophisticated credit management capabilities.

The design builds upon the existing architecture that includes Customer models, PaymentLedgerEntry models, CustomerService, CustomerRepository, and UI components for customer ledger management. The new features will extend these components with credit limit enforcement, automated reminder systems, and collection workflow management.

## Architecture

The enhanced system follows the existing layered architecture pattern with new components integrated at each layer:

```mermaid
graph TD
    A[UI Layer] --> B[Service Layer]
    B --> C[Repository Layer]
    C --> D[Database Layer]
    
    subgraph "UI Layer"
        E[Customer Ledger View]
        F[Admin Dashboard]
        G[Collection Dashboard]
        H[Credit Limit Dialog]
    end
    
    subgraph "Service Layer"
        I[Customer Service]
        J[Credit Limit Service]
        K[Collection Service]
        L[Notification Service]
        M[Reporting Service]
    end
    
    subgraph "Repository Layer"
        N[Customer Repository]
        O[Collection Repository]
        P[Notification Repository]
    end
    
    subgraph "Database Layer"
        Q[(customers table)]
        R[(collection_activities table)]
        S[(notification_log table)]
        T[(collection_status table)]
    end
    
    E --> I
    E --> J
    F --> J
    G --> K
    H --> J
    
    I --> N
    J --> N
    K --> O
    L --> P
    M --> N
    M --> O
    
    N --> Q
    O --> R
    O --> T
    P --> S
```

## Sequence Diagrams

### Credit Limit Enforcement Flow

```mermaid
sequenceDiagram
    participant UI as Cashier Dashboard
    participant SS as Sales Service
    participant CS as Customer Service
    participant CLS as Credit Limit Service
    participant CR as Customer Repository
    
    UI->>SS: process_credit_sale(customer_id, amount)
    SS->>CLS: check_credit_limit(customer_id, new_amount)
    CLS->>CR: get_customer(customer_id)
    CR-->>CLS: customer_data
    CLS->>CLS: calculate_new_balance(current + new_amount)
    CLS->>CLS: validate_against_limit(new_balance, credit_limit)
    
    alt Credit limit exceeded
        CLS-->>SS: CreditLimitExceeded(limit, current, requested)
        SS-->>UI: Error: Credit limit exceeded
        UI->>UI: show_credit_limit_warning()
    else Credit limit OK
        CLS-->>SS: CreditApproved
        SS->>CS: process_credit_sale(customer_id, amount)
        CS-->>SS: sale_created
        SS-->>UI: Sale completed
    end
```

### Collection Workflow with Automated Reminders

```mermaid
sequenceDiagram
    participant Scheduler as Background Scheduler
    participant CS as Collection Service
    participant NS as Notification Service
    participant CR as Customer Repository
    participant ColR as Collection Repository
    
    Scheduler->>CS: run_daily_collection_check()
    CS->>CR: get_customers_with_overdue_balances()
    CR-->>CS: overdue_customers[]
    
    loop For each overdue customer
        CS->>CS: calculate_aging_days(customer)
        CS->>CS: determine_collection_action(aging_days)
        
        alt 30 days overdue
            CS->>NS: send_reminder(customer, "first_reminder")
            CS->>ColR: log_collection_activity(customer, "first_reminder_sent")
        else 60 days overdue
            CS->>NS: send_reminder(customer, "second_reminder")
            CS->>ColR: log_collection_activity(customer, "second_reminder_sent")
        else 90+ days overdue
            CS->>NS: send_escalation_notice(customer, "final_notice")
            CS->>ColR: log_collection_activity(customer, "final_notice_sent")
            CS->>ColR: update_collection_status(customer, "escalated")
        end
    end
```

## Components and Interfaces

### Component 1: CreditLimitService

**Purpose**: Manages credit limit enforcement and validation for customers

**Interface**:
```python
class CreditLimitService:
    def set_credit_limit(self, customer_id: int, limit: Decimal) -> None
    def get_credit_limit(self, customer_id: int) -> Decimal
    def check_credit_availability(self, customer_id: int, requested_amount: Decimal) -> CreditCheckResult
    def get_credit_utilization(self, customer_id: int) -> CreditUtilization
    def get_customers_near_limit(self, threshold_percentage: float = 80.0) -> List[Customer]
    def validate_credit_sale(self, customer_id: int, sale_amount: Decimal) -> ValidationResult
```

**Responsibilities**:
- Enforce credit limits during sales processing
- Calculate credit utilization and availability
- Provide warnings for customers approaching limits
- Validate credit sales against established limits

### Component 2: CollectionService

**Purpose**: Manages collection workflow and automated reminder system

**Interface**:
```python
class CollectionService:
    def run_daily_collection_check(self) -> CollectionSummary
    def get_overdue_customers(self, aging_days: int = None) -> List[OverdueCustomer]
    def send_collection_reminder(self, customer_id: int, reminder_type: str) -> bool
    def update_collection_status(self, customer_id: int, status: CollectionStatus) -> None
    def get_collection_history(self, customer_id: int) -> List[CollectionActivity]
    def generate_collection_report(self, start_date: datetime, end_date: datetime) -> CollectionReport
    def escalate_account(self, customer_id: int, reason: str) -> None
```

**Responsibilities**:
- Execute daily aging analysis and reminder scheduling
- Send automated reminders based on aging buckets
- Track collection activities and status changes
- Manage escalation workflow for severely overdue accounts

### Component 3: NotificationService

**Purpose**: Handles email/SMS notifications for collection reminders

**Interface**:
```python
class NotificationService:
    def send_email_reminder(self, customer: Customer, template: str, context: dict) -> bool
    def send_sms_reminder(self, customer: Customer, message: str) -> bool
    def get_notification_templates(self) -> Dict[str, NotificationTemplate]
    def log_notification(self, customer_id: int, type: str, status: str) -> None
    def get_notification_history(self, customer_id: int) -> List[NotificationLog]
```

**Responsibilities**:
- Send email and SMS notifications
- Manage notification templates
- Log all notification attempts and results
- Handle notification failures and retries

### Component 4: Enhanced Customer Model

**Purpose**: Extended customer model with credit limit and collection status

**Interface**:
```python
class Customer:
    # Existing fields...
    credit_limit: Decimal
    collection_status: CollectionStatus
    last_reminder_date: Optional[datetime]
    
    def get_available_credit(self) -> Decimal
    def get_credit_utilization_percentage(self) -> float
    def is_over_credit_limit(self) -> bool
    def days_since_last_payment(self) -> int
    def get_oldest_unpaid_sale_age(self) -> int
```

## Data Models

### Model 1: CreditLimit

```python
class CreditLimit:
    customer_id: int
    credit_limit: Decimal
    set_by_user_id: int
    set_date: datetime
    previous_limit: Optional[Decimal]
    notes: str
    
    def validate(self) -> None
    def is_sufficient_for_amount(self, amount: Decimal, current_balance: Decimal) -> bool
```

**Validation Rules**:
- Credit limit must be non-negative
- Customer must exist in system
- Set by user must be valid admin user

### Model 2: CollectionActivity

```python
class CollectionActivity:
    activity_id: int
    customer_id: int
    activity_type: CollectionActivityType  # reminder_sent, call_made, email_sent, escalated
    activity_date: datetime
    performed_by_user_id: int
    notes: str
    reminder_type: Optional[str]  # first_reminder, second_reminder, final_notice
    success: bool
    
    def validate(self) -> None
```

**Validation Rules**:
- Activity type must be valid enum value
- Customer must exist
- Activity date cannot be in future
- Performed by user must be valid

### Model 3: CollectionStatus

```python
class CollectionStatus:
    customer_id: int
    status: CollectionStatusType  # current, reminder_sent, follow_up_needed, escalated, suspended
    status_date: datetime
    updated_by_user_id: int
    notes: str
    next_action_date: Optional[datetime]
    
    def validate(self) -> None
    def is_active_collection(self) -> bool
```

**Validation Rules**:
- Status must be valid enum value
- Status date cannot be in future
- Next action date must be after status date if provided

### Model 4: NotificationLog

```python
class NotificationLog:
    log_id: int
    customer_id: int
    notification_type: NotificationType  # email, sms
    template_used: str
    sent_date: datetime
    delivery_status: DeliveryStatus  # sent, delivered, failed, bounced
    recipient_address: str  # email or phone
    error_message: Optional[str]
    
    def validate(self) -> None
```

## Algorithmic Pseudocode

### Main Credit Limit Enforcement Algorithm

```pascal
ALGORITHM enforceCreditLimit(customer_id, sale_amount)
INPUT: customer_id of type Integer, sale_amount of type Decimal
OUTPUT: result of type CreditCheckResult

BEGIN
  ASSERT customer_id > 0 AND sale_amount > 0
  
  // Step 1: Get customer and current balance
  customer ← customerRepository.getById(customer_id)
  IF customer = NULL THEN
    RETURN CreditCheckResult(false, "Customer not found")
  END IF
  
  // Step 2: Check if customer has credit limit set
  credit_limit ← customer.credit_limit
  IF credit_limit = NULL OR credit_limit = 0 THEN
    RETURN CreditCheckResult(true, "No credit limit set")
  END IF
  
  // Step 3: Calculate new balance after sale
  current_balance ← customer.total_balance_due
  new_balance ← current_balance + sale_amount
  
  // Step 4: Check against credit limit
  IF new_balance > credit_limit THEN
    available_credit ← credit_limit - current_balance
    RETURN CreditCheckResult(false, "Credit limit exceeded", available_credit)
  END IF
  
  // Step 5: Check if approaching limit (within 10%)
  utilization_percentage ← (new_balance / credit_limit) * 100
  IF utilization_percentage >= 90 THEN
    RETURN CreditCheckResult(true, "Warning: Approaching credit limit", credit_limit - new_balance)
  END IF
  
  RETURN CreditCheckResult(true, "Credit approved")
END
```

**Preconditions:**
- customer_id is positive integer
- sale_amount is positive decimal
- Customer repository is available and functional

**Postconditions:**
- Returns valid CreditCheckResult
- If approved, customer can proceed with sale
- If rejected, includes available credit information
- No side effects on customer data

**Loop Invariants:** N/A (no loops in this algorithm)

### Collection Workflow Processing Algorithm

```pascal
ALGORITHM processCollectionWorkflow()
INPUT: None (runs on all overdue customers)
OUTPUT: summary of type CollectionSummary

BEGIN
  summary ← initializeCollectionSummary()
  current_date ← getCurrentDate()
  
  // Step 1: Get all customers with outstanding balances
  customers_with_balance ← customerRepository.getCustomersWithBalance()
  
  // Step 2: Process each customer for collection actions
  FOR each customer IN customers_with_balance DO
    ASSERT customer.total_balance_due > 0
    
    // Calculate aging for oldest unpaid sale
    oldest_sale ← getOldestUnpaidSale(customer.customer_id)
    IF oldest_sale ≠ NULL THEN
      days_overdue ← (current_date - oldest_sale.sale_date).days
      
      // Determine collection action based on aging
      action ← determineCollectionAction(customer, days_overdue)
      
      IF action ≠ "no_action" THEN
        success ← executeCollectionAction(customer, action)
        logCollectionActivity(customer.customer_id, action, success)
        updateCollectionSummary(summary, action, success)
      END IF
    END IF
  END FOR
  
  RETURN summary
END

ALGORITHM determineCollectionAction(customer, days_overdue)
INPUT: customer of type Customer, days_overdue of type Integer
OUTPUT: action of type String

BEGIN
  last_reminder ← getLastReminderDate(customer.customer_id)
  days_since_reminder ← (getCurrentDate() - last_reminder).days IF last_reminder ≠ NULL ELSE 999
  
  // First reminder: 30 days overdue, no reminder in last 7 days
  IF days_overdue >= 30 AND days_overdue < 60 AND days_since_reminder >= 7 THEN
    RETURN "first_reminder"
  END IF
  
  // Second reminder: 60 days overdue, no reminder in last 7 days
  IF days_overdue >= 60 AND days_overdue < 90 AND days_since_reminder >= 7 THEN
    RETURN "second_reminder"
  END IF
  
  // Final notice: 90+ days overdue, no final notice in last 14 days
  IF days_overdue >= 90 AND days_since_reminder >= 14 THEN
    RETURN "final_notice"
  END IF
  
  RETURN "no_action"
END
```

**Preconditions:**
- Customer repository is available
- Current date is valid
- Collection service is properly initialized

**Postconditions:**
- All eligible customers receive appropriate collection actions
- Collection activities are logged
- Collection summary reflects all actions taken
- Customer collection statuses are updated appropriately

**Loop Invariants:**
- All processed customers have outstanding balances > 0
- Collection actions are only taken for customers meeting aging criteria
- All collection activities are properly logged

## Key Functions with Formal Specifications

### Function 1: validateCreditSale()

```python
def validate_credit_sale(self, customer_id: int, sale_amount: Decimal) -> ValidationResult
```

**Preconditions:**
- `customer_id` is positive integer
- `sale_amount` is positive decimal
- Customer exists in database
- Credit limit service is initialized

**Postconditions:**
- Returns ValidationResult with approval status
- If rejected, includes specific reason and available credit
- If approved with warning, includes utilization information
- No modifications to customer data

**Loop Invariants:** N/A (no loops)

### Function 2: sendCollectionReminder()

```python
def send_collection_reminder(self, customer_id: int, reminder_type: str) -> bool
```

**Preconditions:**
- `customer_id` is positive integer and customer exists
- `reminder_type` is valid reminder type ("first_reminder", "second_reminder", "final_notice")
- Customer has valid contact information (email or phone)
- Notification service is available

**Postconditions:**
- Returns true if notification sent successfully
- Collection activity is logged regardless of success/failure
- Customer's last_reminder_date is updated on success
- Collection status is updated appropriately

**Loop Invariants:** N/A (no loops)

### Function 3: calculateAgingAnalysis()

```python
def calculate_aging_analysis(self, as_of_date: datetime = None) -> AgingAnalysis
```

**Preconditions:**
- `as_of_date` is valid date (defaults to current date)
- Customer repository is available
- Sale repository is available

**Postconditions:**
- Returns complete aging analysis with 30/60/90+ day buckets
- All customers with balances are categorized correctly
- Aging calculations are based on oldest unpaid sale date
- Total amounts in all buckets sum to total outstanding

**Loop Invariants:**
- For each customer processed: total_due = sum of all aging buckets
- All customers in analysis have outstanding balance > 0

## Example Usage

```python
# Example 1: Credit limit enforcement during sale
credit_service = CreditLimitService(customer_repository)
customer_service = CustomerService(customer_repository, sale_repository)

# Set credit limit for customer
credit_service.set_credit_limit(customer_id=123, limit=Decimal("5000.00"))

# Check credit before processing sale
check_result = credit_service.check_credit_availability(
    customer_id=123, 
    requested_amount=Decimal("1500.00")
)

if check_result.approved:
    # Process the credit sale
    sale = customer_service.process_credit_sale(
        customer_id=123,
        cart=shopping_cart,
        amount_paid=Decimal("500.00")
    )
    print(f"Sale processed: {sale.bill_number}")
else:
    print(f"Credit denied: {check_result.reason}")
    print(f"Available credit: Rs {check_result.available_credit}")

# Example 2: Collection workflow execution
collection_service = CollectionService(customer_repository, notification_service)

# Run daily collection check
summary = collection_service.run_daily_collection_check()
print(f"Reminders sent: {summary.reminders_sent}")
print(f"Accounts escalated: {summary.accounts_escalated}")

# Get overdue customers for manual review
overdue_90_plus = collection_service.get_overdue_customers(aging_days=90)
for customer in overdue_90_plus:
    print(f"Customer {customer.name}: Rs {customer.amount_due} overdue for {customer.days_overdue} days")

# Example 3: Credit utilization monitoring
customers_near_limit = credit_service.get_customers_near_limit(threshold_percentage=85.0)
for customer in customers_near_limit:
    utilization = credit_service.get_credit_utilization(customer.customer_id)
    print(f"{customer.name}: {utilization.percentage:.1f}% of Rs {utilization.credit_limit} limit used")
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Credit Limit Enforcement

*For any* customer with an established credit limit, when a credit sale would cause their balance to exceed the limit, the sale should be rejected with available credit information.

**Validates: Requirements 2.2**

### Property 2: Credit Limit Storage Round Trip

*For any* valid credit limit value set for a customer, retrieving the credit limit should return the same value with proper timestamp and user attribution.

**Validates: Requirements 1.1, 1.4**

### Property 3: Credit Limit Validation

*For any* credit limit value, the system should accept non-negative values and reject negative values.

**Validates: Requirements 1.3**

### Property 4: Credit Limit Audit Trail

*For any* sequence of credit limit changes for a customer, the system should preserve all previous limit values for audit purposes.

**Validates: Requirements 1.2**

### Property 5: Credit Utilization Calculation

*For any* customer with a credit limit, the utilization percentage should equal (current_balance / credit_limit) * 100.

**Validates: Requirements 3.1**

### Property 6: Credit Warning Threshold

*For any* credit sale that would put a customer between 90-100% of their credit limit, the system should approve the sale but provide a warning message.

**Validates: Requirements 2.3**

### Property 7: Collection Reminder Timing

*For any* customer with overdue balance, reminders should be sent at 30, 60, and 90+ day intervals with appropriate frequency limits (7 days for first/second reminders, 14 days for final notices).

**Validates: Requirements 4.2, 4.3, 4.4**

### Property 8: Aging Analysis Completeness

*For any* aging analysis, the sum of all aging buckets should equal the total outstanding balance, and each customer's total should equal the sum of their aging bucket amounts.

**Validates: Requirements 6.3**

### Property 9: Aging Bucket Categorization

*For any* customer with outstanding sales, their balance should be categorized into the correct aging bucket based on the date of their oldest unpaid sale.

**Validates: Requirements 6.1, 6.2**

### Property 10: Collection Activity Logging

*For any* collection action taken (automated or manual), the system should log the activity with date, type, outcome, and user attribution where applicable.

**Validates: Requirements 5.1, 5.2, 5.3**

### Property 11: Collection Status Escalation

*For any* customer who receives a final notice (90+ days overdue), their collection status should be updated to "escalated".

**Validates: Requirements 4.5**

### Property 12: Notification Template Selection

*For any* collection reminder sent, the system should use the appropriate template based on the reminder type (first, second, final notice).

**Validates: Requirements 7.3**

### Property 13: Notification Fallback Logic

*For any* customer without email address, the system should attempt SMS notification if a phone number is available.

**Validates: Requirements 7.2**

### Property 14: Collection History Completeness

*For any* customer, the collection history should include all activities in chronological order (most recent first) with no missing entries.

**Validates: Requirements 5.4, 5.5**

### Property 15: Access Control Enforcement

*For any* user without administrative privileges, attempts to modify credit limits should be rejected.

**Validates: Requirements 10.1**

### Property 16: Audit Trail Completeness

*For any* credit limit change or collection activity, the system should maintain complete audit trails with user identification and timestamps.

**Validates: Requirements 10.2, 10.5**

## Error Handling

### Error Scenario 1: Credit Limit Exceeded

**Condition**: Customer attempts credit sale that would exceed their credit limit
**Response**: Reject sale with specific error message showing available credit
**Recovery**: Allow user to modify sale amount or process partial payment

### Error Scenario 2: Notification Delivery Failure

**Condition**: Email or SMS reminder fails to send due to invalid contact info or service issues
**Response**: Log failure with error details, mark notification as failed
**Recovery**: Retry notification with alternative contact method if available, escalate to manual follow-up

### Error Scenario 3: Collection Service Unavailable

**Condition**: Daily collection check fails due to service or database issues
**Response**: Log error and send alert to administrators
**Recovery**: Retry collection check with exponential backoff, maintain queue of pending actions

### Error Scenario 4: Invalid Credit Limit Setting

**Condition**: Admin attempts to set negative or invalid credit limit
**Response**: Reject change with validation error message
**Recovery**: Preserve existing credit limit, prompt for valid input

## Testing Strategy

### Unit Testing Approach

Focus on individual component functionality with comprehensive test coverage for:
- Credit limit validation logic with edge cases (zero limits, negative amounts)
- Collection workflow decision trees with various aging scenarios
- Notification service with mock email/SMS providers
- Data model validation with invalid inputs
- Repository operations with database constraints

Target 90%+ code coverage with emphasis on business logic paths.

### Property-Based Testing Approach

**Property Test Library**: Hypothesis (Python)

Implement property-based tests for:
- Credit limit enforcement across all possible customer/amount combinations
- Aging analysis calculations with random date ranges and customer data
- Collection reminder scheduling with various overdue scenarios
- Credit utilization calculations with boundary conditions

Generate thousands of test cases to verify universal properties hold.

### Integration Testing Approach

Test complete workflows end-to-end:
- Credit sale process from UI through database persistence
- Collection workflow from aging analysis through notification delivery
- Admin credit limit management through UI components
- Reporting integration with new credit management data

Use test database with realistic data volumes to verify performance.

## Performance Considerations

**Credit Limit Checks**: Implement caching for frequently accessed credit limits to reduce database queries during high-volume sales periods. Cache invalidation on limit updates.

**Collection Processing**: Optimize daily collection runs with batch processing and database indexing on customer balance and sale dates. Consider running during off-peak hours.

**Aging Analysis**: Pre-calculate aging buckets for reporting dashboards to avoid expensive real-time calculations. Update incrementally as payments are received.

**Notification Queuing**: Implement asynchronous notification processing to prevent blocking sales operations. Use message queue for reliable delivery.

## Security Considerations

**Credit Limit Access Control**: Restrict credit limit modification to admin users only. Log all credit limit changes with user attribution and timestamps.

**Customer Data Protection**: Ensure collection communications comply with data privacy regulations. Implement opt-out mechanisms for automated reminders.

**Audit Trail**: Maintain comprehensive logs of all credit decisions, collection activities, and status changes for compliance and dispute resolution.

**Notification Security**: Validate email addresses and phone numbers before sending notifications. Implement rate limiting to prevent abuse.

## Dependencies

**External Libraries**:
- `smtplib` and `email` for email notifications
- `requests` or SMS provider SDK for SMS notifications
- `schedule` or `APScheduler` for automated collection runs
- `jinja2` for notification templates

**Internal Dependencies**:
- Existing CustomerService and CustomerRepository
- SalesService for credit sale integration
- ReportingService for analytics integration
- Database migration tools for schema updates

**Configuration Requirements**:
- SMTP server settings for email notifications
- SMS provider API credentials
- Collection workflow timing parameters
- Credit limit default values and policies