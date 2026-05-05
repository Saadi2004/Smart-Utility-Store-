# Implementation Plan: Smart Utility Store & Billing Management System

## Overview

This implementation plan breaks down the POS system into incremental coding steps, starting with core infrastructure (database and data models), then building business logic services, and finally implementing the user interface. Each major component includes property-based tests to verify correctness properties from the design document.

The implementation uses Python 3.8+ with:
- Tkinter for GUI
- SQLite3 for database
- bcrypt for password hashing
- hypothesis for property-based testing
- unittest for unit testing

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create directory structure: `src/`, `tests/unit/`, `tests/property/`, `tests/integration/`
  - Create `requirements.txt` with dependencies: bcrypt, hypothesis
  - Create `src/__init__.py` and module structure
  - Set up database schema SQL file
  - _Requirements: 6.1, 8.3_

- [ ] 2. Implement database layer and data models
  - [x] 2.1 Create DatabaseManager class with connection management
    - Implement `get_connection()`, `initialize_database()`, `execute_query()`, `execute_command()`
    - Implement transaction support: `begin_transaction()`, `commit_transaction()`, `rollback_transaction()`
    - Create database schema with all tables (users, products, sales, sale_items)
    - Add indexes for performance optimization
    - _Requirements: 6.1, 6.2, 6.4_
  
  - [x] 2.2 Create data model classes
    - Implement `User`, `Product`, `Sale`, `SaleItem`, `Cart`, `CartItem` classes
    - Add validation methods to each model
    - Implement `__eq__` methods for comparison in tests
    - _Requirements: 2.1, 4.2, 5.1_
  
  - [x] 2.3 Implement repository classes
    - Create `UserRepository` with CRUD operations
    - Create `ProductRepository` with CRUD and search operations
    - Create `SaleRepository` with CRUD and date range queries
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 5.2, 7.2_
  
  - [ ]* 2.4 Write property test for database persistence
    - **Property 16: Sale Persistence Round Trip**
    - **Validates: Requirements 5.2, 6.1**
  
  - [ ]* 2.5 Write property test for database integrity
    - **Property 17: Database Operations Maintain Data Integrity**
    - **Validates: Requirements 6.4, 6.5**

- [ ] 3. Implement authentication and authorization module
  - [x] 3.1 Create AuthenticationService class
    - Implement `hash_password()` using bcrypt
    - Implement `verify_password()` for credential checking
    - Implement `login()` to authenticate users and create sessions
    - Implement `logout()` to terminate sessions
    - Implement `get_current_user()` to retrieve session user
    - _Requirements: 1.1, 1.2, 1.5, 1.6_
  
  - [x] 3.2 Create Session class for session management
    - Implement session creation with unique session_id
    - Track login time and active status
    - Store current user and role information
    - _Requirements: 1.5_
  
  - [ ]* 3.3 Write property test for authentication success
    - **Property 1: Authentication Success Grants Appropriate Access**
    - **Validates: Requirements 1.1, 1.3, 1.4**
  
  - [ ]* 3.4 Write property test for invalid credentials
    - **Property 2: Invalid Credentials Reject Login**
    - **Validates: Requirements 1.2**
  
  - [ ]* 3.5 Write unit tests for password hashing
    - Test that passwords are hashed (not stored as plain text)
    - Test that same password produces different hashes (salt)
    - Test that verification works correctly
    - _Requirements: 1.6_

- [x] 4. Checkpoint - Ensure database and authentication tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 5. Implement product management module
  - [x] 5.1 Create ProductService class
    - Implement `create_product()` with validation
    - Implement `get_product()` to retrieve by ID
    - Implement `update_product()` with validation
    - Implement `delete_product()` to remove products
    - Implement `list_products()` with optional filters
    - Implement `search_products()` for name/category search
    - Implement `validate_product()` for input validation
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.7_
  
  - [ ]* 5.2 Write property test for product creation
    - **Property 3: Product Creation Assigns Unique Identifier**
    - **Validates: Requirements 2.1**
  
  - [ ]* 5.3 Write property test for product updates
    - **Property 4: Product Updates Preserve Identity**
    - **Validates: Requirements 2.3**
  
  - [ ]* 5.4 Write property test for product deletion
    - **Property 5: Product Deletion Removes from Database**
    - **Validates: Requirements 2.4**
  
  - [ ]* 5.5 Write property test for product validation
    - **Property 6: Invalid Product Data Rejected**
    - **Validates: Requirements 2.5**
  
  - [ ]* 5.6 Write property test for product search
    - **Property 7: Product Search Returns Matching Results**
    - **Validates: Requirements 2.7**
  
  - [ ]* 5.7 Write property test for required fields
    - **Property 22: Required Fields Must Be Present**
    - **Validates: Requirements 10.5**

- [ ] 6. Implement inventory management module
  - [x] 6.1 Create InventoryService class
    - Implement `get_stock_level()` to retrieve current quantity
    - Implement `update_stock()` to adjust quantities
    - Implement `check_availability()` to verify stock before sale
    - Implement `get_low_stock_products()` for inventory alerts
    - Implement `adjust_inventory()` for manual adjustments
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ]* 6.2 Write property test for inventory decrements
    - **Property 8: Sale Decrements Inventory**
    - **Validates: Requirements 3.1**
  
  - [ ]* 6.3 Write property test for inventory accuracy
    - **Property 9: Inventory Reflects Current Stock**
    - **Validates: Requirements 3.2**
  
  - [ ]* 6.4 Write unit test for out-of-stock marking
    - Test that products with zero quantity are marked as out of stock
    - _Requirements: 3.3_

- [ ] 7. Implement sales processing module
  - [x] 7.1 Create Cart and CartItem classes with business logic
    - Implement `add_item()` to add products to cart
    - Implement `remove_item()` to remove products from cart
    - Implement `update_item_quantity()` to modify quantities
    - Implement `calculate_totals()` to compute subtotal, tax, and total
    - Implement `clear()` to empty cart after sale
    - _Requirements: 4.2, 4.4, 4.5, 4.6, 4.7_
  
  - [x] 7.2 Create SalesService class
    - Implement `create_cart()` to initialize new cart
    - Implement `add_to_cart()` with stock validation
    - Implement `remove_from_cart()` to remove items
    - Implement `update_cart_item()` to modify quantities
    - Implement `calculate_totals()` to compute cart totals
    - Implement `process_sale()` to complete transaction (create sale, update inventory, generate bill)
    - Implement `generate_bill()` to create formatted bill
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.7, 5.1, 5.2_
  
  - [ ]* 7.3 Write property test for cart stock validation
    - **Property 11: Cart Addition Respects Stock Limits**
    - **Validates: Requirements 4.3**
  
  - [ ]* 7.4 Write property test for cart total calculation
    - **Property 12: Cart Totals Calculate Correctly**
    - **Validates: Requirements 4.7**
  
  - [ ]* 7.5 Write property test for cart modifications
    - **Property 13: Cart Modifications Update Totals Immediately**
    - **Validates: Requirements 4.4, 4.5**
  
  - [ ]* 7.6 Write property test for bill completeness
    - **Property 14: Bill Contains Complete Transaction Data**
    - **Validates: Requirements 5.1**
  
  - [ ]* 7.7 Write property test for bill number uniqueness
    - **Property 15: Bill Numbers Are Sequential and Unique**
    - **Validates: Requirements 5.6**
  
  - [ ]* 7.8 Write unit tests for sales transaction flow
    - Test complete sale process from cart to bill
    - Test inventory updates after sale
    - Test cart clearing after sale completion
    - _Requirements: 3.1, 4.2, 5.1, 5.5_

- [x] 8. Checkpoint - Ensure core business logic tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 9. Implement reporting module
  - [x] 9.1 Create ReportingService class
    - Implement `get_sales_summary()` for period summaries
    - Implement `get_transaction_history()` with date filtering
    - Implement `get_transaction_details()` for specific sales
    - Implement `generate_daily_report()` for daily summaries
    - Implement `generate_period_report()` for custom date ranges
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_
  
  - [ ]* 9.2 Write property test for sales report calculations
    - **Property 18: Sales Report Calculations Are Accurate**
    - **Validates: Requirements 7.1**
  
  - [ ]* 9.3 Write property test for date range filtering
    - **Property 19: Transaction History Filtering Works Correctly**
    - **Validates: Requirements 7.4**
  
  - [ ]* 9.4 Write unit tests for report generation
    - Test daily report with sample data
    - Test period report with multiple transactions
    - Test empty period handling
    - _Requirements: 7.1, 7.5_

- [ ] 10. Implement error handling and validation
  - [x] 10.1 Create custom exception classes
    - Create `ValidationError` with field and message
    - Create `BusinessLogicError` for business rule violations
    - Create `DatabaseError` for database operation failures
    - _Requirements: 10.1, 10.2_
  
  - [x] 10.2 Add validation to all service methods
    - Add input validation to ProductService methods
    - Add stock validation to SalesService methods
    - Add credential validation to AuthenticationService
    - Raise appropriate exceptions with specific messages
    - _Requirements: 2.5, 4.3, 10.1, 10.4, 10.5_
  
  - [ ]* 10.3 Write property test for validation errors
    - **Property 20: Validation Errors Are Specific**
    - **Validates: Requirements 10.1**
  
  - [ ]* 10.4 Write property test for numeric validation
    - **Property 21: Numeric Inputs Must Be Positive**
    - **Validates: Requirements 10.4**
  
  - [ ]* 10.5 Write unit tests for error handling
    - Test database error handling
    - Test out-of-stock error handling
    - Test validation error messages
    - _Requirements: 10.2, 10.3, 10.6_

- [ ] 11. Implement user interface - Login screen
  - [x] 11.1 Create main application window and login screen
    - Create `Application` class to manage main window
    - Create `LoginView` class with username/password fields
    - Implement login button handler to call AuthenticationService
    - Display error messages for invalid credentials
    - Navigate to appropriate dashboard based on role
    - _Requirements: 1.1, 1.2, 1.3, 1.4_
  
  - [ ]* 11.2 Write integration test for login flow
    - Test successful admin login navigates to admin dashboard
    - Test successful cashier login navigates to cashier dashboard
    - Test invalid credentials show error message
    - _Requirements: 1.1, 1.2, 1.3, 1.4_

- [ ] 12. Implement user interface - Admin dashboard
  - [x] 12.1 Create AdminDashboardView class
    - Create navigation menu for products, inventory, reports
    - Implement logout functionality
    - Create layout with sidebar and content area
    - _Requirements: 1.3_
  
  - [x] 12.2 Create ProductManagementView for CRUD operations
    - Create product list table with all products
    - Create "Add Product" form with validation
    - Create "Edit Product" form with pre-filled data
    - Create "Delete Product" confirmation dialog
    - Implement search/filter functionality
    - Wire all buttons to ProductService methods
    - Display success/error messages
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.7_
  
  - [x] 12.3 Create InventoryView for stock management
    - Display all products with current quantities
    - Highlight low stock and out-of-stock products
    - Create manual adjustment form
    - Wire to InventoryService methods
    - _Requirements: 3.2, 3.3, 3.4_
  
  - [x] 12.4 Create ReportsView for sales analysis
    - Create date range selector
    - Display sales summary (total revenue, transaction count)
    - Display transaction history table
    - Implement transaction detail view
    - Create daily/weekly/monthly report tabs
    - Wire to ReportingService methods
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [ ] 13. Implement user interface - Cashier dashboard
  - [x] 13.1 Create CashierDashboardView class
    - Create product search bar
    - Create cart display area
    - Create totals display (subtotal, tax, total)
    - Create action buttons (add to cart, remove, complete sale)
    - Implement logout functionality
    - _Requirements: 1.4, 4.1, 4.6, 4.7_
  
  - [x] 13.2 Implement sales processing UI logic
    - Wire product search to ProductService
    - Wire add to cart to SalesService with stock validation
    - Implement quantity adjustment in cart
    - Implement item removal from cart
    - Update totals display in real-time
    - Display stock availability warnings
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.7_
  
  - [x] 13.3 Implement bill generation and printing
    - Create "Complete Sale" button handler
    - Call SalesService.process_sale() to finalize transaction
    - Generate formatted bill with all required information
    - Create print dialog or save to file option
    - Clear cart after successful sale
    - Display success message with bill number
    - _Requirements: 5.1, 5.2, 5.4, 5.5, 5.6_
  
  - [ ]* 13.4 Write integration test for sales flow
    - Test complete cashier workflow: search → add to cart → modify → complete sale
    - Verify inventory updates after sale
    - Verify bill generation
    - _Requirements: 4.1, 4.2, 4.4, 5.1, 3.1_

- [ ] 14. Checkpoint - Ensure UI integration tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 15. Add initial data and application startup
  - [x] 15.1 Create database initialization script
    - Create default admin user (username: admin, password: admin123)
    - Create default cashier user (username: cashier, password: cashier123)
    - Create sample products for testing
    - Run on first application startup
    - _Requirements: 1.1, 6.2_
  
  - [x] 15.2 Create main application entry point
    - Create `main.py` with application startup logic
    - Initialize database if not exists
    - Load configuration
    - Launch login window
    - Handle application shutdown gracefully
    - _Requirements: 6.2, 6.3, 8.4_

- [ ] 16. Add bill formatting and printing functionality
  - [x] 16.1 Create BillFormatter class
    - Format bill with store header
    - Format itemized product list with columns
    - Format totals section (subtotal, tax, total)
    - Add bill number and timestamp
    - Create text-based receipt format
    - _Requirements: 5.1, 5.4_
  
  - [ ] 16.2 Implement print functionality
    - Create print dialog using Tkinter
    - Implement save to file option (txt format)
    - Handle print errors gracefully
    - _Requirements: 5.3_

- [ ] 17. Add configuration and packaging setup
  - [x] 17.1 Create configuration file
    - Create `config.ini` for application settings
    - Add database path configuration
    - Add tax rate configuration
    - Add store information (name, address for bills)
    - _Requirements: 5.1, 8.4_
  
  - [ ] 17.2 Create PyInstaller spec file
    - Create `pos_system.spec` for executable packaging
    - Include all dependencies
    - Include database schema file
    - Include configuration file
    - Set application icon and metadata
    - _Requirements: 8.1, 8.2, 8.3_
  
  - [ ] 17.3 Create build script
    - Create `build.py` or `build.sh` to run PyInstaller
    - Test executable creation
    - Verify executable runs standalone
    - _Requirements: 8.1, 8.2, 8.5_

- [ ] 18. Final testing and polish
  - [ ]* 18.1 Run full test suite
    - Run all unit tests
    - Run all property tests (minimum 100 iterations each)
    - Run all integration tests
    - Verify test coverage meets goals
    - _Requirements: All_
  
  - [x] 18.2 Add error logging
    - Create logging configuration
    - Add file-based error logging
    - Log all exceptions with stack traces
    - Log database operations for debugging
    - _Requirements: 10.6_
  
  - [x] 18.3 Add user documentation
    - Create README.md with installation instructions
    - Document default credentials
    - Document basic usage for admin and cashier
    - Document how to build executable
    - _Requirements: 8.1, 8.2_

- [x] 19. Final checkpoint - Complete system verification
  - Ensure all tests pass, ask the user if questions arise.
  - Verify executable builds successfully
  - Verify all requirements are met

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- Integration tests validate end-to-end workflows
- Checkpoints ensure incremental validation throughout development
- The implementation follows a bottom-up approach: database → business logic → UI
- All property tests should run with minimum 100 iterations using hypothesis
- Test tags should follow format: **Feature: smart-utility-pos, Property {number}: {property_text}**
