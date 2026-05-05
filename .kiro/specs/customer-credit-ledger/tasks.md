# Implementation Plan: Customer Credit/Ledger (Due Payments)

## Overview

This implementation plan breaks down the customer credit/ledger feature into discrete, actionable coding tasks. The approach follows a bottom-up strategy: database schema → models → repositories → services → UI components → integration. Each task builds on previous work, with checkpoints to validate functionality incrementally.

## Tasks

- [x] 1. Database schema migration
  - Create migration script to add customers table, payment_ledger table, and update sales table with new columns
  - Include indexes for performance (customer name, phone, payment_status, dates)
  - Handle SQLite foreign key constraint addition (requires table recreation for sales table)
  - Add rollback capability in migration script
  - Test migration on copy of existing database
  - _Requirements: 1.1, 3.1-3.6, 4.1-4.3_

- [x] 2. Implement Customer model
  - [x] 2.1 Create Customer class in src/models/customer.py
    - Add fields: customer_id, name, phone, email, total_balance_due, created_date, updated_date
    - Implement validate() method with name/phone/balance validation
    - Implement has_outstanding_balance() helper method
    - Use Decimal for total_balance_due
    - _Requirements: 1.1, 1.4, 9.4_
  
  - [x] 2.2 Write property test for customer validation
    - **Property 9: Customer validation rejects empty required fields**
    - **Validates: Requirements 1.4**
  
  - [ ]* 2.3 Write unit tests for Customer model
    - Test validation with valid data
    - Test edge cases (empty email, zero balance)
    - _Requirements: 1.1, 1.5_

- [x] 3. Implement PaymentLedgerEntry model
  - [x] 3.1 Create PaymentLedgerEntry class in src/models/payment_ledger.py
    - Add fields: ledger_id, customer_id, sale_id, amount_paid, payment_date, received_by, notes
    - Implement validate() method
    - Use Decimal for amount_paid
    - _Requirements: 4.1, 4.5_
  
  - [ ]* 3.2 Write property test for payment validation
    - **Property 15: Payment validation prevents negative amounts**
    - **Validates: Requirements 4.5**
  
  - [ ]* 3.3 Write unit tests for PaymentLedgerEntry model
    - Test validation with valid data
    - Test optional sale_id and notes fields
    - _Requirements: 4.2, 4.3, 4.8_


- [x] 4. Update Sale model for credit sales
  - [x] 4.1 Add new fields to Sale class in src/models/sale.py
    - Add customer_id, amount_paid, amount_due, payment_status fields
    - Update __init__ to handle new parameters with defaults for backward compatibility
    - Implement is_credit_sale() and is_fully_paid() helper methods
    - Implement calculate_payment_status() method
    - Update validate() method to include new field validation
    - _Requirements: 2.1, 2.3, 2.4, 2.5, 3.1-3.5_
  
  - [ ] 4.2 Write property test for payment status calculation
    - **Property 5: Payment status calculation correctness**
    - **Validates: Requirements 2.3, 2.4, 2.5**
  
  - [ ]* 4.3 Write property test for amount due calculation
    - **Property 6: Amount due calculation**
    - **Validates: Requirements 2.1**
  
  - [ ]* 4.4 Write property test for sale payment validation
    - **Property 11: Sale payment amount validation**
    - **Validates: Requirements 11.1, 11.2**
  
  - [ ]* 4.5 Write unit tests for updated Sale model
    - Test backward compatibility (existing sales without credit fields)
    - Test credit sale creation
    - Test edge cases (zero payment, full payment, partial payment)
    - _Requirements: 2.1-2.5_

- [x] 5. Implement CustomerRepository
  - [x] 5.1 Create CustomerRepository class in src/database/customer_repository.py
    - Implement create(customer) method
    - Implement get_by_id(customer_id) method
    - Implement get_by_phone(phone) method for exact match
    - Implement search_by_name(name) method with case-insensitive partial matching
    - Implement search_by_phone(phone) method with partial matching
    - Implement update(customer) method with updated_date handling
    - Implement update_balance(customer_id, amount_change) method
    - Implement delete(customer_id) method with balance check
    - Implement get_all() and get_customers_with_balance() methods
    - Use DatabaseManager for all operations
    - _Requirements: 1.1-1.7, 9.4, 11.5_
  
  - [ ]* 5.2 Write property test for customer search by name
    - **Property 7: Customer search by name is case-insensitive and partial**
    - **Validates: Requirements 1.2**
  
  - [ ]* 5.3 Write property test for customer search by phone
    - **Property 8: Customer search by phone is partial match**
    - **Validates: Requirements 1.3**
  
  - [ ]* 5.4 Write property test for customer ID uniqueness
    - **Property 10: Customer ID uniqueness**
    - **Validates: Requirements 1.6**
  
  - [ ]* 5.5 Write property test for updated_date changes
    - **Property 2: Customer updates modify timestamp**
    - **Validates: Requirements 1.7, 9.6**
  
  - [ ]* 5.6 Write unit tests for CustomerRepository
    - Test CRUD operations
    - Test balance update operations
    - Test deletion with outstanding balance (should fail)
    - Test transaction rollback scenarios
    - _Requirements: 1.1-1.7, 11.5_


- [x] 6. Add payment ledger methods to CustomerRepository
  - [x] 6.1 Implement add_payment(payment) method
    - Insert payment into payment_ledger table
    - Return PaymentLedgerEntry with assigned ledger_id
    - _Requirements: 4.1, 4.6, 4.7_
  
  - [x] 6.2 Implement get_payment_history(customer_id) method
    - Query all payments for customer ordered by date descending
    - Return list of PaymentLedgerEntry objects
    - _Requirements: 5.4_
  
  - [x] 6.3 Implement get_payments_by_sale(sale_id) method
    - Query payments linked to specific sale
    - _Requirements: 4.2_
  
  - [x] 6.4 Implement get_payments_by_date_range(start_date, end_date) method
    - Query payments within date range
    - _Requirements: 10.4_
  
  - [ ]* 6.5 Write property test for payment ledger completeness
    - **Property 14: Payment ledger entry completeness**
    - **Validates: Requirements 4.1**
  
  - [ ]* 6.6 Write property test for payment date auto-set
    - **Property 17: Payment date is automatically set**
    - **Validates: Requirements 4.6**
  
  - [ ]* 6.7 Write property test for cashier information storage
    - **Property 18: Payment stores cashier information**
    - **Validates: Requirements 4.7**
  
  - [ ]* 6.8 Write unit tests for payment ledger operations
    - Test payment creation and retrieval
    - Test optional sale_id handling
    - Test date range queries
    - _Requirements: 4.1-4.8_

- [x] 7. Update SaleRepository for credit sales
  - [x] 7.1 Update create(sale) method to handle new credit fields
    - Insert customer_id, amount_paid, amount_due, payment_status
    - Maintain backward compatibility for sales without credit fields
    - _Requirements: 2.1-2.8, 3.1-3.5_
  
  - [x] 7.2 Update _row_to_sale() method to map new fields
    - Handle NULL customer_id for regular sales
    - Set defaults for amount_paid (total) and payment_status ('Paid') if NULL
    - _Requirements: 3.1-3.5_
  
  - [x] 7.3 Implement get_credit_sales_by_customer(customer_id) method
    - Query sales where customer_id matches and amount_due > 0
    - Order by sale_date descending
    - _Requirements: 5.3_
  
  - [x] 7.4 Implement get_sales_by_payment_status(payment_status) method
    - Filter sales by payment_status
    - _Requirements: 10.6_
  
  - [x] 7.5 Implement get_outstanding_sales() method
    - Query sales where payment_status IN ('Partial', 'Unpaid')
    - _Requirements: 10.1_
  
  - [ ]* 7.6 Write property test for credit sale customer link
    - **Property 13: Credit sale links to customer**
    - **Validates: Requirements 2.8**
  
  - [ ]* 7.7 Write unit tests for updated SaleRepository
    - Test credit sale creation and retrieval
    - Test backward compatibility with existing sales
    - Test credit sale queries
    - _Requirements: 2.1-2.8, 3.1-3.5_

- [x] 8. Checkpoint - Ensure repository tests pass
  - Run all repository tests
  - Verify database operations work correctly
  - Ensure all tests pass, ask the user if questions arise.


- [x] 9. Implement CustomerService
  - [x] 9.1 Create CustomerService class in src/services/customer_service.py
    - Initialize with CustomerRepository and SaleRepository dependencies
    - Implement create_customer(name, phone, email) method with validation
    - Implement get_customer(customer_id) method
    - Implement search_customers(search_term) method (searches both name and phone)
    - Implement update_customer(customer) method
    - Implement delete_customer(customer_id) method with balance check
    - Implement get_customers_with_outstanding_balance() method
    - _Requirements: 1.1-1.7, 11.5_
  
  - [ ]* 9.2 Write property test for customer creation
    - **Property 1: Customer creation stores all required fields**
    - **Validates: Requirements 1.1**
  
  - [ ]* 9.3 Write property test for customer deletion protection
    - **Property 21: Customer deletion protection**
    - **Validates: Requirements 11.5**
  
  - [ ]* 9.4 Write unit tests for customer management
    - Test customer creation with duplicate phone
    - Test search functionality
    - Test update operations
    - _Requirements: 1.1-1.7_

- [x] 10. Implement payment processing in CustomerService
  - [x] 10.1 Implement receive_payment() method
    - Validate payment amount > 0 and <= customer balance
    - Create PaymentLedgerEntry
    - Update customer balance using transaction
    - If sale_id provided and payment completes that sale, update sale payment_status
    - Return created payment entry
    - _Requirements: 4.1-4.8, 9.2, 11.4_
  
  - [x] 10.2 Implement get_customer_payment_history(customer_id) method
    - Delegate to repository
    - _Requirements: 5.4_
  
  - [x] 10.3 Implement get_customer_credit_sales(customer_id) method
    - Delegate to sale repository
    - _Requirements: 5.3_
  
  - [x] 10.4 Implement calculate_customer_balance(customer_id) method
    - Sum amount_due from all customer sales
    - Subtract sum of amount_paid from all customer payments
    - Use for verification and reconciliation
    - _Requirements: 9.5_
  
  - [ ]* 10.5 Write property test for payment decreases balance
    - **Property 4: Payments decrease customer balance**
    - **Validates: Requirements 4.4, 9.2**
  
  - [ ]* 10.6 Write property test for payment validation
    - **Property 16: Payment validation prevents overpayment**
    - **Validates: Requirements 11.4**
  
  - [ ]* 10.7 Write property test for balance never negative
    - **Property 19: Balance never goes negative**
    - **Validates: Requirements 9.4**
  
  - [ ]* 10.8 Write property test for balance calculation consistency
    - **Property 20: Balance calculation consistency**
    - **Validates: Requirements 9.5**
  
  - [ ]* 10.9 Write unit tests for payment processing
    - Test successful payment
    - Test payment with sale_id link
    - Test overpayment rejection
    - Test transaction rollback on error
    - _Requirements: 4.1-4.8, 9.2, 11.4_


- [x] 11. Implement analytics methods in CustomerService
  - [x] 11.1 Implement get_total_outstanding_credit() method
    - Sum total_balance_due for all customers with balance > 0
    - _Requirements: 10.1_
  
  - [x] 11.2 Implement get_credit_sales_summary(start_date, end_date) method
    - Calculate total credit sales in date range
    - Calculate total payments received in date range
    - Calculate current outstanding balance
    - Count customers with outstanding balance
    - Return dictionary with all metrics
    - _Requirements: 10.1-10.4_
  
  - [ ]* 11.3 Write property test for credit reporting accuracy
    - **Property 23: Credit sales reporting accuracy**
    - **Validates: Requirements 10.1**
  
  - [ ]* 11.4 Write unit tests for analytics methods
    - Test with various date ranges
    - Test with no credit sales
    - Test with mixed paid/unpaid sales
    - _Requirements: 10.1-10.4_

- [x] 12. Update SalesService for credit sales
  - [x] 12.1 Add CustomerService dependency to SalesService
    - Update __init__ to accept customer_service parameter
    - _Requirements: 2.1-2.8_
  
  - [x] 12.2 Update process_sale() method to support credit sales
    - Add customer_id and amount_paid optional parameters
    - Default amount_paid to cart.total if not specified
    - Calculate amount_due = cart.total - amount_paid
    - Validate: if amount_due > 0, customer_id must be provided
    - Calculate payment_status using Sale.calculate_payment_status()
    - Create sale with credit fields
    - If credit sale, update customer balance via CustomerService
    - Use transaction to ensure atomicity
    - _Requirements: 2.1-2.8, 9.1, 11.2, 11.3_
  
  - [ ]* 12.3 Write property test for credit sale increases balance
    - **Property 3: Credit sales increase customer balance**
    - **Validates: Requirements 2.6, 9.1**
  
  - [ ]* 12.4 Write property test for credit sale requires customer
    - **Property 12: Credit sale requires customer**
    - **Validates: Requirements 2.2, 11.3**
  
  - [ ]* 12.5 Write unit tests for credit sale processing
    - Test full payment sale (no credit)
    - Test partial payment sale
    - Test zero payment sale
    - Test credit sale without customer (should fail)
    - Test transaction rollback on error
    - _Requirements: 2.1-2.8_

- [x] 13. Checkpoint - Ensure service tests pass
  - Run all service layer tests
  - Verify business logic works correctly
  - Test integration between CustomerService and SalesService
  - Ensure all tests pass, ask the user if questions arise.


- [x] 14. Update BillFormatter for credit sales
  - [x] 14.1 Update format_bill() method in src/services/bill_formatter.py
    - Check if sale is credit sale (amount_due > 0)
    - For credit sales, add customer name and phone to bill header
    - Add payment status line
    - If not fully paid, add "Amount Paid: Rs X" line
    - If not fully paid, add "Amount Due: Rs X" line
    - If fully paid, add "PAID IN FULL" stamp
    - Maintain existing formatting for regular sales
    - _Requirements: 7.1-7.6_
  
  - [ ]* 14.2 Write property test for bill credit information
    - **Property 22: Bill formatting includes credit information**
    - **Validates: Requirements 7.1, 7.2, 7.3, 7.5**
  
  - [ ]* 14.3 Write unit tests for updated bill formatter
    - Test regular cash sale bill (no changes)
    - Test credit sale bill with partial payment
    - Test credit sale bill with zero payment
    - Test fully paid credit sale bill
    - Verify all required information is present
    - _Requirements: 7.1-7.6_

- [ ] 15. Create AddCustomerDialog UI component
  - [x] 15.1 Create AddCustomerDialog class in src/ui/add_customer_dialog.py
    - Inherit from tk.Toplevel
    - Add input fields: name (required), phone (required), email (optional)
    - Add Save and Cancel buttons
    - Implement validate_inputs() method
    - Implement save_customer() method that calls CustomerService
    - Show error messages for validation failures
    - Return created customer on success
    - _Requirements: 1.1, 1.4, 1.5, 6.2_
  
  - [ ]* 15.2 Write unit tests for AddCustomerDialog
    - Test validation with empty name
    - Test validation with empty phone
    - Test successful customer creation
    - Test duplicate phone handling
    - _Requirements: 1.1, 1.4_

- [ ] 16. Create ReceivePaymentDialog UI component
  - [x] 16.1 Create ReceivePaymentDialog class in src/ui/receive_payment_dialog.py
    - Inherit from tk.Toplevel
    - Display customer name and current balance (read-only)
    - Add amount input field with validation
    - Add optional sale selection dropdown
    - Add notes text area
    - Add Confirm and Cancel buttons
    - Implement validate_amount() method (> 0 and <= balance)
    - Implement process_payment() method that calls CustomerService
    - Show success/error messages
    - _Requirements: 4.1-4.8, 11.4_
  
  - [ ]* 16.2 Write unit tests for ReceivePaymentDialog
    - Test validation with negative amount
    - Test validation with amount > balance
    - Test successful payment processing
    - Test payment with sale link
    - _Requirements: 4.1-4.8, 11.4_


- [ ] 17. Create CustomerLedgerView UI component
  - [x] 17.1 Create CustomerLedgerView class in src/ui/customer_ledger_view.py
    - Inherit from tk.Frame
    - Add search bar with search button
    - Add customer list (Treeview) showing name, phone, balance
    - Add customer details panel (name, phone, email, balance)
    - Add "Receive Payment" button
    - Add credit sales table (Treeview) showing bill_number, date, total, paid, due, status
    - Add payment history table (Treeview) showing date, amount, cashier, notes
    - Add "Back" button to return to dashboard
    - Implement search_customers() method
    - Implement select_customer() method to load details
    - Implement show_customer_details() method
    - Implement open_receive_payment_dialog() method
    - Implement refresh_customer_data() method
    - _Requirements: 5.1-5.8, 12.1-12.5_
  
  - [ ]* 17.2 Write integration tests for CustomerLedgerView
    - Test customer search functionality
    - Test customer selection and details display
    - Test payment dialog opening
    - Test data refresh after payment
    - _Requirements: 5.1-5.8_

- [ ] 18. Update CashierDashboardView for credit sales
  - [x] 18.1 Add credit sale components to checkout section in src/ui/cashier_dashboard_view.py
    - Add customer selection dropdown (Combobox) with "Select Customer (Optional)" default
    - Add "Add New Customer" button next to dropdown
    - Add "Amount Received" input field (default to grand total)
    - Add "Amount Due" display label (read-only, calculated)
    - Implement on_customer_selected() callback
    - Implement on_amount_received_changed() callback to calculate amount_due
    - Implement calculate_amount_due() method
    - Update finalize_sale() to pass customer_id and amount_paid to SalesService
    - Implement show_credit_confirmation() dialog when amount_due > 0
    - Implement validate_credit_sale() method (require customer if amount_due > 0)
    - _Requirements: 6.1-6.8, 2.7_
  
  - [x] 18.2 Implement open_add_customer_dialog() method
    - Open AddCustomerDialog
    - On success, refresh customer dropdown and select new customer
    - _Requirements: 6.2_
  
  - [ ]* 18.3 Write integration tests for updated cashier dashboard
    - Test credit sale with customer selection
    - Test credit sale without customer (should show error)
    - Test amount due calculation
    - Test credit confirmation dialog
    - Test add customer flow
    - _Requirements: 6.1-6.8_

- [ ] 19. Add Customer Ledger button to dashboards
  - [x] 19.1 Update AdminDashboardView in src/ui/admin_dashboard_view.py
    - Add "Customer Ledger" button to main menu
    - Implement open_customer_ledger() method
    - _Requirements: 12.2, 12.3_
  
  - [x] 19.2 Update CashierDashboardView in src/ui/cashier_dashboard_view.py
    - Add "Customer Ledger" button to main menu
    - Implement open_customer_ledger() method
    - _Requirements: 12.1, 12.3_
  
  - [ ]* 19.3 Write integration tests for navigation
    - Test opening customer ledger from admin dashboard
    - Test opening customer ledger from cashier dashboard
    - Test back navigation
    - _Requirements: 12.1-12.5_


- [ ] 20. Update ReportingService for credit sales analytics
  - [x] 20.1 Add CustomerService dependency to ReportingService
    - Update __init__ in src/services/reporting_service.py
    - _Requirements: 10.1-10.6_
  
  - [x] 20.2 Add credit sales metrics to existing reports
    - Update get_sales_summary() to include payment_status breakdown
    - Add total_outstanding_credit field
    - Add num_customers_with_balance field
    - _Requirements: 10.1, 10.2_
  
  - [x] 20.3 Implement get_credit_sales_report(start_date, end_date) method
    - Get credit sales summary from CustomerService
    - Format report with credit metrics
    - Include list of customers with outstanding balances
    - _Requirements: 10.1-10.4_
  
  - [x] 20.4 Add payment_status filter to get_sales_by_date_range()
    - Add optional payment_status parameter
    - Filter sales by status if provided
    - _Requirements: 10.6_
  
  - [ ]* 20.5 Write unit tests for updated reporting service
    - Test credit sales report generation
    - Test payment status filtering
    - Test with various date ranges
    - _Requirements: 10.1-10.6_

- [ ] 21. Update ReportsView UI for credit analytics
  - [x] 21.1 Add credit sales section to src/ui/reports_view.py
    - Add "Credit Sales Report" button
    - Display total outstanding credit
    - Display number of customers with balance
    - Add payment status filter dropdown to sales reports
    - Implement show_credit_sales_report() method
    - _Requirements: 10.1-10.6_
  
  - [ ]* 21.2 Write integration tests for reports view
    - Test credit sales report display
    - Test payment status filtering
    - _Requirements: 10.1-10.6_

- [ ] 22. Create database migration script
  - [ ] 22.1 Create migrate_add_credit_ledger.py in project root
    - Backup existing database
    - Create customers table
    - Create payment_ledger table
    - Recreate sales table with new columns and foreign keys
    - Migrate existing sales data with default values
    - Create all indexes
    - Verify migration success
    - Provide rollback instructions
    - _Requirements: 1.1, 3.1-3.6, 4.1-4.3_
  
  - [ ]* 22.2 Test migration script
    - Test on copy of production database
    - Verify all existing data preserved
    - Verify new tables created correctly
    - Verify foreign keys work
    - Test rollback procedure
    - _Requirements: 1.1, 3.1-3.6, 4.1-4.3_

- [x] 23. Update main.py to wire new dependencies
  - [x] 23.1 Initialize CustomerRepository and CustomerService
    - Create instances with proper dependencies
    - Pass CustomerService to SalesService
    - Pass CustomerService to ReportingService
    - _Requirements: All_
  
  - [x] 23.2 Update dashboard initialization
    - Pass CustomerService to CashierDashboardView
    - Pass CustomerService to AdminDashboardView
    - _Requirements: 12.1-12.5_

- [ ] 24. Final checkpoint - End-to-end testing
  - [ ] 24.1 Test complete credit sale flow
    - Create customer
    - Process credit sale
    - Verify balance updated
    - Verify bill shows credit info
    - _Requirements: 1.1-2.8, 6.1-6.8, 7.1-7.6_
  
  - [ ] 24.2 Test complete payment flow
    - Open customer ledger
    - Search for customer
    - Receive payment
    - Verify balance updated
    - Verify payment history shows entry
    - _Requirements: 4.1-4.8, 5.1-5.8_
  
  - [ ] 24.3 Test credit sales reporting
    - Generate credit sales report
    - Verify metrics are accurate
    - Test payment status filtering
    - _Requirements: 10.1-10.6_
  
  - [ ] 24.4 Test error scenarios
    - Credit sale without customer
    - Payment exceeding balance
    - Delete customer with balance
    - _Requirements: 2.2, 11.4, 11.5_
  
  - [ ] 24.5 Test backward compatibility
    - Process regular cash sale
    - Verify existing functionality unchanged
    - Verify old sales display correctly
    - _Requirements: All_
  
  - [ ]* 24.6 Run all tests
    - Execute full test suite (unit + property + integration)
    - Verify all tests pass
    - Fix any failing tests
  
  - [ ] 24.7 Final verification
    - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional test tasks and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties across all inputs
- Unit tests validate specific examples, edge cases, and error conditions
- The implementation follows bottom-up approach: database → models → repositories → services → UI
- All monetary values use Decimal type to avoid floating-point precision issues
- All database operations that modify multiple tables use transactions for atomicity
- Migration script includes backup and rollback capabilities for safety
