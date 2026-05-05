# Requirements Document: Customer Credit/Ledger (Due Payments)

## Introduction

This feature enables the POS system to handle credit sales where customers can pay partially or defer payment entirely. It provides comprehensive customer management, credit tracking, and payment ledger functionality to manage outstanding balances and payment history.

## Glossary

- **System**: The POS application (Tkinter + SQLite)
- **Customer**: A registered individual who can make purchases on credit
- **Credit_Sale**: A sale transaction where the amount paid is less than the grand total
- **Ledger**: The payment history and balance tracking system for customers
- **Amount_Paid**: The actual money received from customer during a transaction
- **Amount_Due**: The pending balance remaining after a partial or zero payment
- **Payment_Status**: The state of a sale ('Paid', 'Partial', 'Unpaid')
- **Cashier**: A user with cashier role who can process sales and receive payments
- **Admin**: A user with admin role who has full access to all features
- **Grand_Total**: The final total amount for a sale including all items and taxes

## Requirements

### Requirement 1: Customer Management

**User Story:** As a cashier, I want to register and manage customer information, so that I can track who owes money to the store.

#### Acceptance Criteria

1. WHEN a cashier creates a new customer, THE System SHALL store customer_id, name, phone, email (optional), total_balance_due (initialized to 0), created_date, and updated_date
2. WHEN a cashier searches for a customer by name, THE System SHALL return all customers whose names contain the search term (case-insensitive)
3. WHEN a cashier searches for a customer by phone, THE System SHALL return all customers whose phone numbers contain the search digits
4. THE System SHALL require customer name and phone number as mandatory fields
5. THE System SHALL allow email to be optional or empty
6. WHEN a customer is created, THE System SHALL assign a unique customer_id automatically
7. THE System SHALL update the updated_date field whenever customer information changes

### Requirement 2: Credit Sale Processing

**User Story:** As a cashier, I want to process sales with partial or zero payment, so that customers can buy items even when they don't have full payment available.

#### Acceptance Criteria

1. WHEN a cashier processes a sale with amount_paid less than grand_total, THE System SHALL create a Credit_Sale with amount_due equal to (grand_total - amount_paid)
2. WHEN a cashier attempts to create a Credit_Sale without selecting a customer, THE System SHALL prevent the sale and display an error message
3. WHEN amount_paid equals zero, THE System SHALL set payment_status to 'Unpaid'
4. WHEN amount_paid is greater than zero but less than grand_total, THE System SHALL set payment_status to 'Partial'
5. WHEN amount_paid equals grand_total, THE System SHALL set payment_status to 'Paid'
6. WHEN a Credit_Sale is created, THE System SHALL add the amount_due to the customer's total_balance_due
7. WHEN a cashier finalizes a Credit_Sale, THE System SHALL display a confirmation dialog showing customer name, amount_paid, and amount_due
8. THE System SHALL link each Credit_Sale to the selected customer via customer_id foreign key

### Requirement 3: Sales Table Schema Updates

**User Story:** As a system architect, I want the sales table to track payment details, so that we can distinguish between fully paid and credit sales.

#### Acceptance Criteria

1. THE System SHALL store amount_paid (decimal) for each sale transaction
2. THE System SHALL store amount_due (decimal) for each sale transaction
3. THE System SHALL store payment_status (text: 'Paid', 'Partial', 'Unpaid') for each sale transaction
4. THE System SHALL store customer_id (integer, nullable foreign key) for each sale transaction
5. WHEN customer_id is NULL, THE System SHALL treat the sale as a regular cash sale
6. THE System SHALL maintain referential integrity between sales and customers tables

### Requirement 4: Payment Ledger Tracking

**User Story:** As a cashier, I want to record payments received from customers, so that we can track when and how much customers pay toward their balance.

#### Acceptance Criteria

1. WHEN a cashier receives a payment from a customer, THE System SHALL create a ledger entry with ledger_id, customer_id, amount_paid, payment_date, received_by (cashier_id), and notes
2. WHEN a payment is linked to a specific sale, THE System SHALL store the sale_id in the ledger entry
3. WHEN a payment is a general payment (not for specific sale), THE System SHALL leave sale_id as NULL
4. WHEN a payment is recorded, THE System SHALL deduct the amount_paid from the customer's total_balance_due
5. THE System SHALL prevent negative payment amounts
6. THE System SHALL automatically set payment_date to the current timestamp
7. THE System SHALL store the cashier_id of the user who received the payment
8. THE System SHALL allow optional notes to be added to payment entries

### Requirement 5: Customer Ledger Dashboard

**User Story:** As a cashier or admin, I want to view customer credit information and payment history, so that I can manage outstanding balances and track payments.

#### Acceptance Criteria

1. WHEN a user opens the Customer Ledger dashboard, THE System SHALL display a search interface for finding customers
2. WHEN a customer is selected, THE System SHALL display customer name, phone, email, and total_balance_due
3. WHEN a customer is selected, THE System SHALL display all Credit_Sales for that customer showing sale_id, date, grand_total, amount_paid, amount_due, and payment_status
4. WHEN a customer is selected, THE System SHALL display all payment history from Payment_Ledger showing payment_date, amount_paid, received_by (cashier name), and notes
5. WHEN a user clicks "Receive Payment" button, THE System SHALL open a payment entry dialog
6. WHEN a payment is successfully recorded, THE System SHALL refresh the customer's balance and payment history display
7. THE System SHALL calculate and display the total amount paid by summing all ledger entries for the customer
8. THE System SHALL sort transaction history by date (most recent first)

### Requirement 6: POS Checkout UI Integration

**User Story:** As a cashier, I want the checkout process to support credit sales seamlessly, so that I can quickly process both cash and credit transactions.

#### Acceptance Criteria

1. WHEN a cashier is at the checkout screen, THE System SHALL display a customer selection dropdown with all registered customers
2. WHEN a cashier clicks "Add New Customer" button, THE System SHALL open a customer registration dialog
3. WHEN a payment method is selected, THE System SHALL display an "Amount Received" input field
4. WHEN amount received is entered, THE System SHALL automatically calculate and display "Amount Due" as (grand_total - amount_received)
5. WHEN amount_due is greater than zero and no customer is selected, THE System SHALL prevent sale finalization and show error message "Please select a customer for credit sales"
6. WHEN amount_due is greater than zero and a customer is selected, THE System SHALL show a confirmation dialog with customer name, amount_received, and amount_due before finalizing
7. WHEN a Credit_Sale is finalized, THE System SHALL update the cart, create the sale record, update customer balance, and clear the checkout screen
8. THE System SHALL default amount_received to grand_total for regular cash sales

### Requirement 7: Bill Formatting Updates

**User Story:** As a cashier, I want printed bills to show payment status and due amounts, so that customers understand their payment obligations.

#### Acceptance Criteria

1. WHEN a bill is generated for a Credit_Sale, THE System SHALL include payment_status on the printed bill
2. WHEN payment_status is 'Partial' or 'Unpaid', THE System SHALL display "Amount Paid: Rs X" on the bill
3. WHEN payment_status is 'Partial' or 'Unpaid', THE System SHALL display "Amount Due: Rs X" on the bill
4. WHEN payment_status is 'Paid', THE System SHALL display "PAID IN FULL" on the bill
5. WHEN a Credit_Sale bill is printed, THE System SHALL include customer name and phone number
6. THE System SHALL maintain existing bill formatting for regular cash sales

### Requirement 8: Access Control and Permissions

**User Story:** As an admin, I want to control who can access credit features, so that we maintain proper financial controls.

#### Acceptance Criteria

1. WHEN a cashier accesses the Customer Ledger, THE System SHALL allow viewing customer information and receiving payments
2. WHEN an admin accesses the Customer Ledger, THE System SHALL allow all operations including viewing all transactions and payment history
3. THE System SHALL display "Customer Ledger" button on both admin and cashier dashboards
4. WHEN a cashier processes a Credit_Sale, THE System SHALL record the cashier_id in the sale record
5. WHEN a cashier receives a payment, THE System SHALL record the cashier_id in the ledger entry

### Requirement 9: Balance Calculation and Updates

**User Story:** As a system, I want to maintain accurate customer balances automatically, so that financial records are always correct.

#### Acceptance Criteria

1. WHEN a Credit_Sale is created, THE System SHALL add amount_due to customer's total_balance_due
2. WHEN a payment is received, THE System SHALL subtract amount_paid from customer's total_balance_due
3. WHEN a sale's amount_due is updated, THE System SHALL recalculate customer's total_balance_due
4. THE System SHALL ensure total_balance_due never becomes negative
5. WHEN calculating total_balance_due, THE System SHALL sum all amount_due from sales minus all amount_paid from ledger entries
6. THE System SHALL update customer's updated_date whenever total_balance_due changes

### Requirement 10: Credit Sales Reporting

**User Story:** As an admin, I want to see analytics on credit sales, so that I can monitor outstanding debts and payment trends.

#### Acceptance Criteria

1. WHEN an admin views reports, THE System SHALL display total outstanding credit (sum of all customers' total_balance_due)
2. WHEN an admin views reports, THE System SHALL display number of customers with outstanding balances
3. WHEN an admin views reports, THE System SHALL display total credit sales amount for selected date range
4. WHEN an admin views reports, THE System SHALL display total payments received for selected date range
5. THE System SHALL include credit sales in existing sales reports with payment_status indicator
6. THE System SHALL allow filtering sales reports by payment_status ('Paid', 'Partial', 'Unpaid', 'All')

### Requirement 11: Data Integrity and Validation

**User Story:** As a system, I want to validate all credit transactions, so that data remains consistent and accurate.

#### Acceptance Criteria

1. THE System SHALL validate that amount_paid is greater than or equal to zero
2. THE System SHALL validate that amount_paid is less than or equal to grand_total
3. THE System SHALL validate that customer exists before creating a Credit_Sale
4. THE System SHALL validate that payment amount does not exceed customer's total_balance_due
5. WHEN a customer is deleted, THE System SHALL prevent deletion if total_balance_due is greater than zero
6. THE System SHALL maintain foreign key constraints between sales, customers, and payment_ledger tables
7. THE System SHALL use database transactions to ensure atomic updates to sales and customer balances

### Requirement 12: User Interface Navigation

**User Story:** As a user, I want easy access to credit features from main dashboards, so that I can efficiently manage customer accounts.

#### Acceptance Criteria

1. WHEN a cashier logs in, THE System SHALL display "Customer Ledger" button on the cashier dashboard
2. WHEN an admin logs in, THE System SHALL display "Customer Ledger" button on the admin dashboard
3. WHEN "Customer Ledger" button is clicked, THE System SHALL open the Customer Ledger dashboard
4. WHEN in Customer Ledger dashboard, THE System SHALL provide a "Back" button to return to main dashboard
5. THE System SHALL maintain consistent navigation patterns with existing UI components
