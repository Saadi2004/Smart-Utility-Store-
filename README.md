# Smart Utility Store & Billing Management System

A desktop Point of Sale (POS) application designed for small to medium retail stores. The system enables store administrators to manage product inventory and cashiers to process sales transactions efficiently. All data is stored locally using SQLite, ensuring the system operates without internet connectivity.

## Features

### For Administrators
- **Product Management**: Add, edit, delete, and search products
- **Inventory Tracking**: Monitor stock levels and receive low stock alerts
- **Sales Reporting**: View sales summaries, transaction history, and revenue reports
- **User Management**: Manage admin and cashier accounts

### For Cashiers
- **Sales Processing**: Quick product search and cart management
- **Bill Generation**: Automatic bill generation with itemized details
- **Real-time Calculations**: Instant subtotal, tax, and total calculations

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Setup Instructions

1. **Clone or download the repository**
   ```bash
   cd smart-utility-pos
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the application** (optional)
   - Edit `config.ini` to customize:
     - Database path
     - Tax rate
     - Store information (name, address, phone, email)
     - Logging settings

4. **Run the application**
   ```bash
   python main.py
   ```

   On first run, the application will:
   - Create the SQLite database
   - Initialize the database schema
   - Create default user accounts
   - Add sample products for testing

## Default Credentials

### Administrator Account
- **Username**: `admin`
- **Password**: `admin123`
- **Access**: Full system access including product management, inventory, and reporting

### Cashier Account
- **Username**: `cashier`
- **Password**: `cashier123`
- **Access**: Sales processing and bill generation only

**Important**: Change these default passwords after first login for security.

## Basic Usage

### For Administrators

1. **Login** with admin credentials
2. **Manage Products**:
   - Navigate to Product Management
   - Add new products with name, price, quantity, and category
   - Edit existing products
   - Delete products no longer in stock
   - Search products by name or category

3. **Monitor Inventory**:
   - View current stock levels
   - Identify low stock and out-of-stock items
   - Manually adjust inventory quantities

4. **View Reports**:
   - Access sales summaries by date range
   - View transaction history
   - Analyze daily, weekly, and monthly sales

### For Cashiers

1. **Login** with cashier credentials
2. **Process Sales**:
   - Search for products by name
   - Add products to cart with desired quantities
   - Modify cart items or remove them
   - View real-time totals (subtotal, tax, total)

3. **Complete Sale**:
   - Click "Complete Sale" to finalize the transaction
   - Generate and print/save the bill
   - Cart automatically clears for next customer

## Building Executable

To create a standalone Windows executable:

### Using PyInstaller

1. **Install PyInstaller**
   ```bash
   pip install pyinstaller
   ```

2. **Build the executable**
   ```bash
   pyinstaller --name="SmartUtilityPOS" --onefile --windowed --icon=icon.ico main.py
   ```

   Options explained:
   - `--name`: Name of the executable
   - `--onefile`: Package everything into a single executable
   - `--windowed`: Hide console window (GUI only)
   - `--icon`: Application icon (optional, requires icon.ico file)

3. **Include additional files**
   
   Create a `pos_system.spec` file for advanced configuration:
   ```python
   # -*- mode: python ; coding: utf-8 -*-

   block_cipher = None

   a = Analysis(
       ['main.py'],
       pathex=[],
       binaries=[],
       datas=[
           ('config.ini', '.'),
           ('src/database/schema.sql', 'src/database'),
       ],
       hiddenimports=[],
       hookspath=[],
       hooksconfig={},
       runtime_hooks=[],
       excludes=[],
       win_no_prefer_redirects=False,
       win_private_assemblies=False,
       cipher=block_cipher,
       noarchive=False,
   )
   
   pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

   exe = EXE(
       pyz,
       a.scripts,
       a.binaries,
       a.zipfiles,
       a.datas,
       [],
       name='SmartUtilityPOS',
       debug=False,
       bootloader_ignore_signals=False,
       strip=False,
       upx=True,
       upx_exclude=[],
       runtime_tmpdir=None,
       console=False,
       disable_windowed_traceback=False,
       argv_emulation=False,
       target_arch=None,
       codesign_identity=None,
       entitlements_file=None,
       icon='icon.ico'
   )
   ```

   Then build with:
   ```bash
   pyinstaller pos_system.spec
   ```

4. **Find the executable**
   - The executable will be in the `dist` folder
   - Copy `config.ini` to the same directory as the executable
   - Distribute the executable and config file together

## Configuration

Edit `config.ini` to customize the application:

```ini
[Database]
database_path = pos_system.db

[Tax]
tax_rate = 10.0

[Store]
store_name = Smart Utility Store
store_address = 123 Main Street, City, State 12345
store_phone = (555) 123-4567
store_email = info@smartutility.com

[Application]
app_title = Smart Utility POS System
version = 1.0.0

[Logging]
log_file = pos_system.log
log_level = INFO
```

## Troubleshooting

### Database Issues
- If the database becomes corrupted, delete `pos_system.db` and restart the application
- The system will automatically recreate the database with default data

### Login Issues
- Ensure you're using the correct default credentials
- Check `pos_system.log` for error messages
- Verify the database file exists and is not locked by another process

### Application Errors
- Check `pos_system.log` for detailed error messages
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Verify `config.ini` exists and is properly formatted

## File Structure

```
smart-utility-pos/
├── main.py                 # Application entry point
├── config.ini              # Configuration file
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── src/
│   ├── config.py          # Configuration loader
│   ├── logging_config.py  # Logging setup
│   ├── exceptions.py      # Custom exceptions
│   ├── database/          # Database layer
│   │   ├── database_manager.py
│   │   ├── schema.sql
│   │   ├── init_data.py
│   │   ├── user_repository.py
│   │   ├── product_repository.py
│   │   └── sale_repository.py
│   ├── models/            # Data models
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── sale.py
│   │   ├── cart.py
│   │   └── session.py
│   ├── services/          # Business logic
│   │   ├── authentication_service.py
│   │   ├── product_service.py
│   │   ├── inventory_service.py
│   │   ├── sales_service.py
│   │   └── reporting_service.py
│   └── ui/                # User interface
│       └── login_view.py
└── tests/                 # Test suite
    ├── unit/
    ├── property/
    └── integration/
```

## Technology Stack

- **Language**: Python 3.8+
- **GUI Framework**: Tkinter (built-in)
- **Database**: SQLite3 (built-in)
- **Password Hashing**: bcrypt
- **Testing**: unittest, hypothesis (property-based testing)

## License

This project is provided as-is for educational and commercial use.

## Support

For issues, questions, or feature requests, please check the log file (`pos_system.log`) for detailed error information.

## Version History

### Version 1.0.0
- Initial release
- User authentication and authorization
- Product management (CRUD operations)
- Inventory tracking
- Sales processing and bill generation
- Sales reporting
- Offline operation with SQLite
- Configurable settings
- Error logging
