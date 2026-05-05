"""Cashier dashboard view for sales processing."""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
from decimal import Decimal, InvalidOperation
import logging

from src.models.cart import Cart
from src.models.session import Session
from src.services.sales_service import SalesService
from src.services.product_service import ProductService
from src.database.product_repository import ProductRepository
from src.database.sale_repository import SaleRepository
from src.services.inventory_service import InventoryService
from src.logging_config import get_logger


class CashierDashboardView:
    """Cashier dashboard for processing sales."""
    
    def __init__(self, root, db_manager, config, session, on_logout=None):
        """Initialize the cashier dashboard.
        
        Args:
            root: Tkinter root window
            db_manager: Database manager instance
            config: Application configuration
            session: Current user session
            on_logout: Optional callback for logout action
        """
        self.root = root
        self.db_manager = db_manager
        self.config = config
        self.session = session
        self.on_logout = on_logout
        self.logger = get_logger(__name__)
        
        # Initialize services
        product_repo = ProductRepository(db_manager)
        sale_repo = SaleRepository(db_manager)
        self.product_service = ProductService(product_repo)
        self.inventory_service = InventoryService(product_repo)
        
        # Initialize customer service for credit sales
        from src.database.customer_repository import CustomerRepository
        from src.services.customer_service import CustomerService
        customer_repo = CustomerRepository(db_manager)
        self.customer_service = CustomerService(customer_repo, sale_repo)
        
        self.sales_service = SalesService(product_repo, sale_repo, self.inventory_service, self.customer_service, config)
        
        # Initialize cart
        self.cart = self.sales_service.create_cart()
        
        # Search results
        self.search_results = []
        
        # Current filter state
        self.current_category_filter = None
        
        # Initialize customer map for payment panel
        self.customer_map = {}
        self.selected_customer_id = None
        
        self.setup_ui()
        self.update_totals_display()
        
        # Load all products initially for browsing
        self.load_all_products()
    
    def setup_ui(self):
        """Setup the cashier dashboard UI."""
        # Main container
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill='both', expand=True)
        
        # Header
        self.create_header(main_frame)
        
        # Content area (2 columns)
        content_frame = tk.Frame(main_frame)
        content_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left column - Product search (store reference for dimming)
        self.left_frame = tk.Frame(content_frame, relief='ridge', borderwidth=2)
        self.left_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        self.create_product_search_section(self.left_frame)
        
        # Right column - Container for swappable panels (Cart / Payment)
        self.right_container = tk.Frame(content_frame, relief='ridge', borderwidth=2)
        self.right_container.pack(side='right', fill='both', expand=True, padx=(5, 0))
        
        # Create both panels but only show cart initially
        self.cart_panel = tk.Frame(self.right_container)
        self.payment_panel = tk.Frame(self.right_container)
        
        # Build the cart panel
        self.create_cart_section(self.cart_panel)
        
        # Build the payment panel (will be shown when "Complete Sale" is clicked)
        self.create_payment_section(self.payment_panel)
        
        # Show cart panel initially
        self.cart_panel.pack(fill='both', expand=True)
        
        # Track current panel state
        self.current_panel = 'cart'  # 'cart' or 'payment'
    
    def create_header(self, parent):
        """Create header with title and buttons."""
        header_frame = tk.Frame(parent, bg='#2196F3', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(
            header_frame,
            text=f"Cashier Dashboard - {self.session.user.username}",
            font=('Arial', 16, 'bold'),
            bg='#2196F3',
            fg='white'
        )
        title_label.pack(side='left', padx=20, pady=15)
        
        # Exit button
        exit_btn = tk.Button(
            header_frame,
            text="Exit",
            command=self.handle_logout,
            bg='#f44336',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        exit_btn.pack(side='right', padx=(5, 20), pady=15)
        
        # Back to Main Menu button
        back_btn = tk.Button(
            header_frame,
            text="← Back to Main Menu",
            command=self.handle_back_to_menu,
            bg='#FF9800',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        back_btn.pack(side='right', padx=5, pady=15)
        
        # Customer Ledger button
        ledger_btn = tk.Button(
            header_frame,
            text="Customer Ledger",
            command=self.open_customer_ledger,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        ledger_btn.pack(side='right', padx=5, pady=15)
    
    def create_product_search_section(self, parent):
        """Create product search section."""
        # Section title
        title_label = tk.Label(
            parent,
            text="Browse Products",
            font=('Arial', 12, 'bold')
        )
        title_label.pack(pady=(10, 5))
        
        # Category filter buttons
        self.create_category_filters(parent)
        
        # Quick access buttons for popular products
        self.create_quick_access_buttons(parent)
        
        # Search bar
        search_frame = tk.Frame(parent)
        search_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(search_frame, text="Search/Filter:").pack(side='left', padx=(0, 5))
        self.search_entry = tk.Entry(search_frame)
        self.search_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        self.search_entry.bind('<KeyRelease>', self.handle_search)
        
        search_btn = tk.Button(
            search_frame,
            text="Search",
            command=self.handle_search,
            bg='#2196F3',
            fg='white'
        )
        search_btn.pack(side='left', padx=(0, 5))
        
        clear_btn = tk.Button(
            search_frame,
            text="Show All",
            command=self.clear_search,
            bg='#9E9E9E',
            fg='white'
        )
        clear_btn.pack(side='left')
        
        # Products label
        results_label = tk.Label(
            parent,
            text="Available Products:",
            font=('Arial', 10, 'bold')
        )
        results_label.pack(pady=(10, 5), padx=10, anchor='w')
        
        # Results table
        results_frame = tk.Frame(parent)
        results_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(results_frame)
        scrollbar.pack(side='right', fill='y')
        
        # Treeview for results
        columns = ('ID', 'Name', 'Price', 'Stock', 'Category')
        self.results_tree = ttk.Treeview(
            results_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set,
            height=10
        )
        scrollbar.config(command=self.results_tree.yview)
        
        # Configure columns
        self.results_tree.heading('ID', text='ID')
        self.results_tree.heading('Name', text='Product Name')
        self.results_tree.heading('Price', text='Price')
        self.results_tree.heading('Stock', text='Stock')
        self.results_tree.heading('Category', text='Category')
        
        self.results_tree.column('ID', width=50, anchor='center')
        self.results_tree.column('Name', width=200)
        self.results_tree.column('Price', width=80, anchor='e')
        self.results_tree.column('Stock', width=60, anchor='center')
        self.results_tree.column('Category', width=100)
        
        # Bind double-click to quickly add item to cart
        self.results_tree.bind('<Double-1>', self.handle_quick_add_to_cart)
        
        self.results_tree.pack(fill='both', expand=True)
        
        # Add to cart section
        add_frame = tk.Frame(parent)
        add_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(add_frame, text="Quantity:").pack(side='left', padx=(0, 5))
        self.quantity_entry = tk.Entry(add_frame, width=10)
        self.quantity_entry.pack(side='left', padx=(0, 10))
        self.quantity_entry.insert(0, "1")
        
        add_btn = tk.Button(
            add_frame,
            text="Add to Cart",
            command=self.handle_add_to_cart,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        add_btn.pack(side='left')
    
    def create_category_filters(self, parent):
        """Create compact category filter buttons."""
        # Compact section with minimal padding
        filter_container = tk.Frame(parent, bg='#FAFAFA')
        filter_container.pack(fill='x', padx=10, pady=(5, 3))
        
        # Compact section title
        tk.Label(
            filter_container,
            text="Filter by Category",
            font=('Arial', 8, 'bold'),
            bg='#FAFAFA',
            fg='#424242'
        ).pack(anchor='w', padx=6, pady=(4, 2))
        
        # Compact content area
        filter_frame = tk.Frame(filter_container, bg='#FAFAFA')
        filter_frame.pack(fill='x', padx=6, pady=(0, 4))
        
        # Get unique categories from products
        try:
            all_products = self.product_service.list_products()
            categories = sorted(set(p.category for p in all_products if p.category))
        except Exception:
            categories = []
        
        # Create compact button container
        btn_container = tk.Frame(filter_frame, bg='#FAFAFA')
        btn_container.pack(fill='x')
        
        # Compact All button
        all_btn = tk.Button(
            btn_container,
            text="All",
            command=lambda: self.filter_by_category(None),
            bg='#2196F3',
            fg='white',
            font=('Arial', 8),
            padx=8,
            pady=2,
            relief='sunken'
        )
        all_btn.pack(side='left', padx=1, pady=1)
        self.all_category_btn = all_btn
        
        # Store category buttons for styling
        self.category_buttons = {'All': all_btn}
        
        # Compact category buttons
        for category in categories:
            btn = tk.Button(
                btn_container,
                text=category,
                command=lambda c=category: self.filter_by_category(c),
                bg='#E0E0E0',
                fg='black',
                font=('Arial', 8),
                padx=8,
                pady=2,
                relief='raised'
            )
            btn.pack(side='left', padx=1, pady=1)
            self.category_buttons[category] = btn
    
    def filter_by_category(self, category):
        """Filter products by category.
        
        Args:
            category: Category name to filter by, or None for all products
        """
        self.current_category_filter = category
        
        # Update button styles
        for cat_name, btn in self.category_buttons.items():
            if (category is None and cat_name == 'All') or (cat_name == category):
                btn.config(bg='#2196F3', fg='white', relief='sunken')
            else:
                btn.config(bg='#E0E0E0', fg='black', relief='raised')
        
        # Apply filter
        self.apply_filters()
    
    def create_quick_access_buttons(self, parent):
        """Create compact quick access buttons for popular items."""
        # Compact section with minimal padding
        quick_container = tk.Frame(parent, bg='#FAFAFA')
        quick_container.pack(fill='x', padx=10, pady=(3, 5))
        
        # Compact section title
        tk.Label(
            quick_container,
            text="⚡ Quick Add",
            font=('Arial', 8, 'bold'),
            bg='#FAFAFA',
            fg='#424242'
        ).pack(anchor='w', padx=6, pady=(4, 2))
        
        # Compact content area
        quick_frame = tk.Frame(quick_container, bg='#FAFAFA')
        quick_frame.pack(fill='x', padx=6, pady=(0, 4))
        
        # Get popular products (you can customize this logic)
        try:
            all_products = self.product_service.list_products()
            # For now, show first 4 products with stock as "popular" (reduced from 6)
            popular_products = [p for p in all_products if p.quantity > 0][:4]
        except Exception:
            popular_products = []
        
        if not popular_products:
            tk.Label(
                quick_frame,
                text="No products available",
                font=('Arial', 7),
                fg='gray',
                bg='#FAFAFA'
            ).pack()
            return
        
        # Create compact button container
        btn_container = tk.Frame(quick_frame, bg='#FAFAFA')
        btn_container.pack(fill='x')
        
        # Create compact quick access buttons
        for product in popular_products:
            btn_text = f"{product.name[:12]}...\nRs {product.price:.0f}" if len(product.name) > 12 else f"{product.name}\nRs {product.price:.0f}"
            btn = tk.Button(
                btn_container,
                text=btn_text,
                command=lambda p=product: self.quick_add_to_cart(p.product_id),
                bg='#4CAF50',
                fg='white',
                font=('Arial', 7),
                padx=6,
                pady=3,
                relief='raised',
                wraplength=80,
                width=10
            )
            btn.pack(side='left', padx=1, pady=1)
    
    def quick_add_to_cart(self, product_id):
        """Quickly add one unit of a product to cart.
        
        Args:
            product_id: ID of the product to add
        """
        try:
            # Add 1 unit to cart
            self.cart = self.sales_service.add_to_cart(self.cart, product_id, 1)
            self.update_cart_display()
            self.update_totals_display()
            
            # Get product name for logging
            product = self.product_service.get_product(product_id)
            if product:
                self.logger.info(f"Quick-added product {product.name} to cart")
        
        except Exception as e:
            self.logger.warning(f"Failed to quick-add to cart: {e}")
            messagebox.showerror("Quick Add Failed", str(e))
    
    def create_cart_section(self, parent):
        """Create cart display section."""
        # Section title
        title_label = tk.Label(
            parent,
            text="Shopping Cart",
            font=('Arial', 12, 'bold')
        )
        title_label.pack(pady=(10, 5))
        
        # Cart items
        cart_frame = tk.Frame(parent)
        cart_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(cart_frame)
        scrollbar.pack(side='right', fill='y')
        
        # Treeview for cart
        columns = ('Product', 'Qty', 'Price', 'Total')
        self.cart_tree = ttk.Treeview(
            cart_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set,
            height=10
        )
        scrollbar.config(command=self.cart_tree.yview)
        
        # Configure columns
        self.cart_tree.heading('Product', text='Product')
        self.cart_tree.heading('Qty', text='Qty')
        self.cart_tree.heading('Price', text='Unit Price')
        self.cart_tree.heading('Total', text='Line Total')
        
        self.cart_tree.column('Product', width=180)
        self.cart_tree.column('Qty', width=60, anchor='center')
        self.cart_tree.column('Price', width=90, anchor='e')
        self.cart_tree.column('Total', width=90, anchor='e')
        
        self.cart_tree.pack(fill='both', expand=True)
        
        # Cart actions
        actions_frame = tk.Frame(parent)
        actions_frame.pack(fill='x', padx=10, pady=5)
        
        remove_btn = tk.Button(
            actions_frame,
            text="Remove Item",
            command=self.handle_remove_from_cart,
            bg='#f44336',
            fg='white',
            padx=10,
            pady=3
        )
        remove_btn.pack(side='left', padx=(0, 5))
        
        update_qty_btn = tk.Button(
            actions_frame,
            text="Update Qty",
            command=self.handle_update_quantity,
            bg='#E0E0E0',
            fg='#333333',
            relief='solid',
            borderwidth=1,
            padx=10,
            pady=3
        )
        update_qty_btn.pack(side='left', padx=(0, 5))
        
        clear_cart_btn = tk.Button(
            actions_frame,
            text="Clear Cart",
            command=self.handle_clear_cart,
            bg='#E0E0E0',
            fg='#333333',
            relief='solid',
            borderwidth=1,
            padx=10,
            pady=3
        )
        clear_cart_btn.pack(side='left')
        
        # Payment Summary Section - Cohesive grouping of totals and checkout
        payment_summary_container = tk.Frame(parent, bg='#E8F5E9', relief='solid', borderwidth=1)
        payment_summary_container.pack(fill='x', padx=10, pady=10)
        
        # Header for payment summary
        summary_header = tk.Label(
            payment_summary_container,
            text="Payment Summary",
            font=('Arial', 10, 'bold'),
            bg='#E8F5E9',
            fg='#2E7D32'
        )
        summary_header.pack(pady=(8, 5))
        
        # Totals display
        totals_frame = tk.Frame(payment_summary_container, relief='flat', bg='#E8F5E9')
        totals_frame.pack(fill='x', padx=15, pady=(0, 10))
        
        self.subtotal_label = tk.Label(
            totals_frame,
            text="Subtotal: Rs 0.00",
            font=('Arial', 11),
            bg='#E8F5E9',
            anchor='e'
        )
        self.subtotal_label.pack(fill='x', pady=2)
        
        self.tax_label = tk.Label(
            totals_frame,
            text="Tax (0%): Rs 0.00",
            font=('Arial', 11),
            bg='#E8F5E9',
            anchor='e'
        )
        self.tax_label.pack(fill='x', pady=2)
        
        # Separator line
        separator = tk.Frame(totals_frame, height=1, bg='#A5D6A7')
        separator.pack(fill='x', pady=5)
        
        self.total_label = tk.Label(
            totals_frame,
            text="TOTAL: Rs 0.00",
            font=('Arial', 15, 'bold'),
            bg='#E8F5E9',
            fg='#1B5E20',
            anchor='e'
        )
        self.total_label.pack(fill='x', pady=(2, 5))
        
        # Complete sale button - inside the payment summary container
        complete_btn = tk.Button(
            payment_summary_container,
            text="✓ Complete Sale",
            command=self.handle_complete_sale,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 12, 'bold'),
            padx=20,
            pady=12,
            cursor='hand2',
            relief='raised',
            borderwidth=2
        )
        complete_btn.pack(fill='x', padx=15, pady=(0, 10))
    
    def create_payment_section(self, parent):
        """Create the payment panel that slides in when completing a sale."""
        # Main container with scrolling capability
        canvas = tk.Canvas(parent, highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        # Create window in canvas and store the window ID
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        
        # Configure scrollable frame to expand with canvas width
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        def on_canvas_configure(event):
            # Make the scrollable frame width match the canvas width
            canvas.itemconfig(canvas_window, width=event.width)
        
        scrollable_frame.bind("<Configure>", on_frame_configure)
        canvas.bind("<Configure>", on_canvas_configure)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Enable mouse wheel scrolling
        def on_mousewheel(event):
            try:
                # Check if canvas still exists before scrolling
                if canvas.winfo_exists():
                    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            except tk.TclError:
                # Canvas has been destroyed, ignore the event
                pass
        
        # Store the mousewheel handler for later use
        self.payment_mousewheel_handler = on_mousewheel
        
        # Bind to canvas only (not globally) to avoid errors when widget is destroyed
        canvas.bind("<MouseWheel>", on_mousewheel)
        
        # Also bind to the scrollable frame so scrolling works when mouse is over content
        scrollable_frame.bind("<MouseWheel>", on_mousewheel)
        
        # Bind to all child widgets recursively
        self._bind_mousewheel_to_children(scrollable_frame, on_mousewheel)
        
        # Pack scrollbar and canvas
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # Force initial width update after packing
        parent.update_idletasks()
        canvas.itemconfig(canvas_window, width=canvas.winfo_width())
        
        # Store references for later use
        self.payment_canvas = canvas
        self.payment_scrollable_frame = scrollable_frame
        self.payment_canvas_window = canvas_window
        
        # Header with title - Compact and clean
        header_frame = tk.Frame(scrollable_frame, bg='#2196F3', height=45)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text="Complete Payment",
            font=('Arial', 15, 'bold'),
            bg='#2196F3',
            fg='white'
        ).pack(expand=True, pady=12)
        
        # Total Amount Display - Compact with subtle label
        total_frame = tk.Frame(scrollable_frame, bg='#F1F8F4', relief='flat', borderwidth=0)
        total_frame.pack(fill='x', padx=15, pady=(10, 8))
        
        # Inner container for better control
        total_inner = tk.Frame(total_frame, bg='#F1F8F4')
        total_inner.pack(pady=6)
        
        tk.Label(
            total_inner,
            text="TOTAL AMOUNT",
            font=('Arial', 9),
            bg='#F1F8F4',
            fg='#888888'
        ).pack()
        
        self.payment_total_label = tk.Label(
            total_inner,
            text="Rs 0.00",
            font=('Arial', 22, 'bold'),
            bg='#F1F8F4',
            fg='#2E7D32'
        )
        self.payment_total_label.pack(pady=(1, 0))
        
        # Payment Type Section
        self.payment_type_container = tk.Frame(scrollable_frame, bg='#FAFAFA')
        self.payment_type_container.pack(fill='x', padx=15, pady=(10, 5))
        
        tk.Label(
            self.payment_type_container,
            text="Payment Type",
            font=('Arial', 10, 'bold'),
            bg='#FAFAFA',
            fg='#424242'
        ).pack(anchor='w', padx=10, pady=(10, 5))
        
        payment_type_frame = tk.Frame(self.payment_type_container, bg='#FAFAFA')
        payment_type_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        self.payment_type_var = tk.StringVar(value="full")
        
        full_payment_radio = tk.Radiobutton(
            payment_type_frame,
            text="Full Payment",
            variable=self.payment_type_var,
            value="full",
            font=('Arial', 10),
            bg='#FAFAFA',
            command=self.toggle_credit_section
        )
        full_payment_radio.pack(side='left', padx=(0, 20))
        
        partial_payment_radio = tk.Radiobutton(
            payment_type_frame,
            text="Partial/Credit Payment",
            variable=self.payment_type_var,
            value="credit",
            font=('Arial', 10),
            bg='#FAFAFA',
            command=self.toggle_credit_section
        )
        partial_payment_radio.pack(side='left')
        
        # Credit Sale Section (hidden by default)
        self.credit_section = tk.Frame(scrollable_frame, bg='#fff3cd')
        
        tk.Label(
            self.credit_section,
            text="⚠ Credit Sale - Customer Required",
            font=('Arial', 9, 'bold'),
            bg='#fff3cd',
            fg='#856404'
        ).pack(anchor='w', padx=10, pady=(10, 5))
        
        customer_frame = tk.Frame(self.credit_section, bg='#fff3cd')
        customer_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        tk.Label(
            customer_frame,
            text="Select Customer:",
            font=('Arial', 10),
            bg='#fff3cd'
        ).pack(side='left', padx=(0, 5))
        
        # Customer dropdown (Combobox)
        self.payment_customer_var = tk.StringVar()
        self.payment_customer_combo = ttk.Combobox(
            customer_frame,
            textvariable=self.payment_customer_var,
            width=30,
            font=('Arial', 10),
            state='readonly'
        )
        self.payment_customer_combo.pack(side='left', padx=(0, 5))
        self.payment_customer_combo.bind('<<ComboboxSelected>>', self.on_customer_selected_from_dropdown)
        
        # Refresh button to reload customer list
        refresh_btn = tk.Button(
            customer_frame,
            text="🔄",
            command=self.load_customers_to_dropdown,
            bg='#2196F3',
            fg='white',
            font=('Arial', 9),
            padx=8,
            pady=3,
            cursor='hand2'
        )
        refresh_btn.pack(side='left')
        
        # Payment Method Section
        payment_method_container = tk.Frame(scrollable_frame, bg='#FAFAFA')
        payment_method_container.pack(fill='x', padx=15, pady=(10, 5))
        
        tk.Label(
            payment_method_container,
            text="Payment Method",
            font=('Arial', 10, 'bold'),
            bg='#FAFAFA',
            fg='#424242'
        ).pack(anchor='w', padx=10, pady=(10, 5))
        
        payment_method_frame = tk.Frame(payment_method_container, bg='#FAFAFA')
        payment_method_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        self.payment_method_var = tk.StringVar(value="Cash")
        
        for method in ["Cash", "Card", "Mobile"]:
            tk.Radiobutton(
                payment_method_frame,
                text=method,
                variable=self.payment_method_var,
                value=method,
                font=('Arial', 10),
                bg='#FAFAFA',
                command=self.on_payment_method_changed
            ).pack(side='left', padx=(0, 15))
        
        # Amount Received Section
        self.amount_container = tk.Frame(scrollable_frame, bg='#FAFAFA')
        self.amount_container.pack(fill='x', padx=15, pady=(10, 5))
        
        self.amount_label = tk.Label(
            self.amount_container,
            text="Amount Received",
            font=('Arial', 10, 'bold'),
            bg='#FAFAFA',
            fg='#424242'
        )
        self.amount_label.pack(anchor='w', padx=10, pady=(10, 5))
        
        amount_frame = tk.Frame(self.amount_container, bg='#FAFAFA')
        amount_frame.pack(fill='x', padx=10, pady=(0, 5))
        
        tk.Label(
            amount_frame,
            text="Rs",
            font=('Arial', 11),
            bg='#FAFAFA'
        ).pack(side='left', padx=(0, 5))
        
        self.payment_amount_entry = tk.Entry(amount_frame, width=20, font=('Arial', 12))
        self.payment_amount_entry.pack(side='left')
        
        # Quick Amount Buttons
        self.quick_amounts_frame = tk.Frame(self.amount_container, bg='#FAFAFA')
        self.quick_amounts_frame.pack(fill='x', padx=10, pady=(5, 10))
        
        self.quick_amounts_label = tk.Label(
            self.quick_amounts_frame,
            text="Quick Amounts:",
            font=('Arial', 9),
            bg='#FAFAFA',
            fg='#666666'
        )
        self.quick_amounts_label.pack(side='left', padx=(0, 10))
        
        # Quick amount buttons will be created dynamically in initialize_payment_panel
        
        # Change Display
        self.change_label = tk.Label(
            self.amount_container,
            text="Change: Rs 0.00",
            font=('Arial', 11, 'bold'),
            bg='#FAFAFA',
            fg='#1B5E20'
        )
        self.change_label.pack(anchor='w', padx=10, pady=(5, 10))
        
        # Bind amount entry to calculate change
        self.payment_amount_entry.bind('<KeyRelease>', self.calculate_change)
        
        # Action Buttons
        button_frame = tk.Frame(scrollable_frame)
        button_frame.pack(fill='x', padx=15, pady=(20, 15))
        
        confirm_btn = tk.Button(
            button_frame,
            text="✓ Confirm Sale",
            command=self.confirm_payment,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 13, 'bold'),
            padx=30,
            pady=15,
            cursor='hand2'
        )
        confirm_btn.pack(fill='x', pady=(0, 10))
        
        cancel_btn = tk.Button(
            button_frame,
            text="← Cancel / Back to Cart",
            command=self.switch_to_cart_panel,
            bg='#757575',
            fg='white',
            font=('Arial', 11),
            padx=20,
            pady=10
        )
        cancel_btn.pack(fill='x')
    
    def switch_to_payment_panel(self):
        """Switch from cart view to payment view."""
        if self.cart.is_empty():
            messagebox.showwarning("Empty Cart", "Cannot complete sale with empty cart")
            return
        
        # Hide cart panel
        self.cart_panel.pack_forget()
        
        # Show payment panel
        self.payment_panel.pack(fill='both', expand=True)
        
        # Dim/disable left panel
        self.dim_left_panel(True)
        
        # Update state
        self.current_panel = 'payment'
        
        # Initialize payment panel with cart total
        self.initialize_payment_panel()
        
        self.logger.info("Switched to payment panel")
    
    def switch_to_cart_panel(self):
        """Switch from payment view back to cart view."""
        # Hide payment panel
        self.payment_panel.pack_forget()
        
        # Show cart panel
        self.cart_panel.pack(fill='both', expand=True)
        
        # Re-enable left panel
        self.dim_left_panel(False)
        
        # Update state
        self.current_panel = 'cart'
        
        self.logger.info("Switched back to cart panel")
    
    def dim_left_panel(self, dimmed):
        """Dim or un-dim the left product panel.
        
        Args:
            dimmed: True to dim/disable, False to enable
        """
        if dimmed:
            # Always recreate overlay to avoid stale widget references
            try:
                if hasattr(self, 'dim_overlay') and self.dim_overlay.winfo_exists():
                    # Overlay exists and is valid, just place it
                    self.dim_overlay.place(x=0, y=0, relwidth=1, relheight=1)
                else:
                    # Create new overlay
                    self.dim_overlay = tk.Frame(
                        self.left_frame,
                        bg='#D3D3D3',
                        cursor='arrow'
                    )
                    # Bind click to prevent interaction
                    self.dim_overlay.bind('<Button-1>', lambda e: 'break')
                    # Place overlay over entire left panel
                    self.dim_overlay.place(x=0, y=0, relwidth=1, relheight=1)
            except Exception as e:
                # If any error, create fresh overlay
                self.dim_overlay = tk.Frame(
                    self.left_frame,
                    bg='#D3D3D3',
                    cursor='arrow'
                )
                self.dim_overlay.bind('<Button-1>', lambda e: 'break')
                self.dim_overlay.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            # Remove overlay
            try:
                if hasattr(self, 'dim_overlay') and self.dim_overlay.winfo_exists():
                    self.dim_overlay.place_forget()
            except Exception:
                pass  # Ignore if overlay doesn't exist
    
    def handle_search(self, event=None):
        """Handle product search/filter."""
        query = self.search_entry.get().strip()
        
        # If no query, just apply category filter
        if not query:
            self.apply_filters()
            return
        
        # Apply both search and category filter
        self.apply_filters()
    
    def apply_filters(self):
        """Apply current search and category filters."""
        # Clear previous results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        query = self.search_entry.get().strip()
        
        try:
            # Get products based on search query
            if query:
                products = self.product_service.search_products(query)
            else:
                products = self.product_service.list_products()
            
            # Apply category filter if set
            if self.current_category_filter:
                products = [p for p in products if p.category == self.current_category_filter]
            
            self.search_results = products
            
            # Display results
            for product in products:
                stock_status = product.quantity if product.quantity > 0 else "Out"
                self.results_tree.insert('', 'end', values=(
                    product.product_id,
                    product.name,
                    f"Rs {product.price:.2f}",
                    stock_status,
                    product.category
                ))
            
            # Show message if no products match
            if not products:
                if self.current_category_filter and query:
                    msg = f"No products found matching '{query}' in category '{self.current_category_filter}'"
                elif self.current_category_filter:
                    msg = f"No products found in category '{self.current_category_filter}'"
                elif query:
                    msg = f"No products found matching '{query}'"
                else:
                    msg = "No products available in inventory"
        
        except Exception as e:
            self.logger.error(f"Filter error: {e}")
            messagebox.showerror("Filter Error", f"Failed to filter products: {e}")
    
    def load_all_products(self):
        """Load and display all products for browsing."""
        # Reset category filter
        self.current_category_filter = None
        
        # Reset category button styles
        if hasattr(self, 'category_buttons'):
            for cat_name, btn in self.category_buttons.items():
                if cat_name == 'All':
                    btn.config(bg='#2196F3', fg='white', relief='sunken')
                else:
                    btn.config(bg='#E0E0E0', fg='black', relief='raised')
        
        # Apply filters (will show all since no filters are set)
        self.apply_filters()
        
        # Show message if no products exist
        if not self.search_results:
            messagebox.showinfo(
                "No Products",
                "No products available in inventory.\nPlease contact admin to add products."
            )
    
    def clear_search(self):
        """Clear search and show all products."""
        self.search_entry.delete(0, tk.END)
        self.load_all_products()
    
    def handle_add_to_cart(self):
        """Handle adding product to cart."""
        # Get selected product
        selection = self.results_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a product to add to cart")
            return
        
        # Get product ID from selection
        item = self.results_tree.item(selection[0])
        product_id = int(item['values'][0])
        
        # Get quantity
        try:
            quantity = int(self.quantity_entry.get())
            if quantity <= 0:
                raise ValueError("Quantity must be positive")
        except ValueError as e:
            messagebox.showerror("Invalid Quantity", "Please enter a valid positive quantity")
            return
        
        try:
            # Add to cart
            self.cart = self.sales_service.add_to_cart(self.cart, product_id, quantity)
            self.update_cart_display()
            self.update_totals_display()
            
            # Reset quantity
            self.quantity_entry.delete(0, tk.END)
            self.quantity_entry.insert(0, "1")
            
            self.logger.info(f"Added product {product_id} (qty: {quantity}) to cart")
        
        except Exception as e:
            self.logger.warning(f"Failed to add to cart: {e}")
            messagebox.showerror("Add to Cart Failed", str(e))
    
    def handle_quick_add_to_cart(self, event):
        """Handle double-click on product to quickly add 1 unit to cart.
        
        If the product is already in the cart, this increments the quantity by 1.
        If the product is not in the cart, this adds 1 unit.
        
        Args:
            event: The double-click event
        """
        # Get selected product
        selection = self.results_tree.selection()
        if not selection:
            return
        
        # Get product ID from selection
        item = self.results_tree.item(selection[0])
        product_id = int(item['values'][0])
        
        try:
            # Add 1 unit to cart (will increment if already exists)
            self.cart = self.sales_service.add_to_cart(self.cart, product_id, 1)
            self.update_cart_display()
            self.update_totals_display()
            
            self.logger.info(f"Quick-added product {product_id} (qty: 1) to cart via double-click")
        
        except Exception as e:
            self.logger.warning(f"Failed to quick-add to cart: {e}")
            messagebox.showerror("Add to Cart Failed", str(e))
    
    def handle_remove_from_cart(self):
        """Handle removing item from cart."""
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item to remove")
            return
        
        # Get product name from selection
        item = self.cart_tree.item(selection[0])
        product_name = item['values'][0]
        
        # Find product ID
        product_id = None
        for cart_item in self.cart.items:
            if cart_item.product_name == product_name:
                product_id = cart_item.product_id
                break
        
        if product_id is None:
            return
        
        try:
            self.cart = self.sales_service.remove_from_cart(self.cart, product_id)
            self.update_cart_display()
            self.update_totals_display()
            self.logger.info(f"Removed product {product_id} from cart")
        
        except Exception as e:
            self.logger.error(f"Failed to remove from cart: {e}")
            messagebox.showerror("Remove Failed", str(e))
    
    def handle_update_quantity(self):
        """Handle updating item quantity in cart."""
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item to update")
            return
        
        # Get product name from selection
        item = self.cart_tree.item(selection[0])
        product_name = item['values'][0]
        current_qty = item['values'][1]
        
        # Find product ID
        product_id = None
        for cart_item in self.cart.items:
            if cart_item.product_name == product_name:
                product_id = cart_item.product_id
                break
        
        if product_id is None:
            return
        
        # Ask for new quantity
        new_qty = tk.simpledialog.askinteger(
            "Update Quantity",
            f"Enter new quantity for {product_name}:",
            initialvalue=current_qty,
            minvalue=1
        )
        
        if new_qty is None:
            return
        
        try:
            self.cart = self.sales_service.update_cart_item(self.cart, product_id, new_qty)
            self.update_cart_display()
            self.update_totals_display()
            self.logger.info(f"Updated product {product_id} quantity to {new_qty}")
        
        except Exception as e:
            self.logger.warning(f"Failed to update quantity: {e}")
            messagebox.showerror("Update Failed", str(e))
    
    def handle_clear_cart(self):
        """Handle clearing all items from the cart."""
        if self.cart.is_empty():
            messagebox.showinfo("Empty Cart", "Cart is already empty")
            return
        
        # Confirm clear action
        confirm = messagebox.askyesno(
            "Clear Cart",
            "Are you sure you want to clear all items from the cart?\n\nThis action cannot be undone."
        )
        
        if not confirm:
            return
        
        try:
            # Create a new empty cart
            self.cart = self.sales_service.create_cart()
            self.update_cart_display()
            self.update_totals_display()
            self.logger.info("Cart cleared")
            messagebox.showinfo("Success", "Cart cleared successfully!")
        
        except Exception as e:
            self.logger.error(f"Failed to clear cart: {e}")
            messagebox.showerror("Clear Failed", str(e))
        except Exception as e:
            self.logger.warning(f"Failed to update quantity: {e}")
            messagebox.showerror("Update Failed", str(e))
    
    def handle_complete_sale(self):
        """Handle completing the sale - switches to payment panel."""
        # Switch to payment panel (validation happens in switch method)
        self.switch_to_payment_panel()
    
    def show_bill_dialog(self, bill_text, bill_number):
        """Show bill in a dialog window."""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Bill - {bill_number}")
        
        # Bill text
        text_widget = scrolledtext.ScrolledText(
            dialog,
            font=('Courier', 10),
            wrap=tk.WORD
        )
        text_widget.pack(fill='both', expand=True, padx=10, pady=10)
        text_widget.insert('1.0', bill_text)
        text_widget.config(state='disabled')
        
        # Buttons
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)
        
        print_btn = tk.Button(
            btn_frame,
            text="🖨 Print Bill",
            command=lambda: self.print_bill(bill_text, bill_number),
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=15,
            pady=5
        )
        print_btn.pack(side='left', padx=5)
        
        save_btn = tk.Button(
            btn_frame,
            text="Save to File",
            command=lambda: self.save_bill_to_file(bill_text, bill_number),
            bg='#2196F3',
            fg='white',
            padx=15,
            pady=5
        )
        save_btn.pack(side='left', padx=5)
        
        close_btn = tk.Button(
            btn_frame,
            text="Close",
            command=dialog.destroy,
            bg='#757575',
            fg='white',
            padx=15,
            pady=5
        )
        close_btn.pack(side='left', padx=5)
        
        messagebox.showinfo(
            "Sale Complete",
            f"Sale completed successfully!\nBill Number: {bill_number}"
        )
        
        # Auto-size dialog to fit content
        dialog.update_idletasks()
        width = dialog.winfo_reqwidth() + 40
        height = dialog.winfo_reqheight() + 20
        # Set minimum size for bill dialog
        min_width = max(width, 600)
        min_height = max(height, 400)
        dialog.geometry(f"{min_width}x{min_height}")
        dialog.minsize(min_width, min_height)
    
    def save_bill_to_file(self, bill_text, bill_number):
        """Save bill to a text file."""
        from tkinter import filedialog
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=f"{bill_number}.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write(bill_text)
                messagebox.showinfo("Success", f"Bill saved to {filename}")
            except Exception as e:
                messagebox.showerror("Save Failed", f"Failed to save bill: {e}")
    
    def print_bill(self, bill_text, bill_number):
        """Print bill to default printer."""
        import tempfile
        import os
        import subprocess
        
        try:
            # Create a temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as temp_file:
                temp_file.write(bill_text)
                temp_filename = temp_file.name
            
            # Print the file using Windows default printer
            # notepad /p prints the file silently to default printer
            if os.name == 'nt':  # Windows
                # Use notepad /p for silent printing
                subprocess.run(['notepad', '/p', temp_filename], check=False)
                
                self.logger.info(f"Bill {bill_number} sent to printer")
                messagebox.showinfo(
                    "Print Sent",
                    f"Bill {bill_number} has been sent to the printer.\n\n"
                    "Note: Notepad print dialog may appear.\n"
                    "Click 'Print' to complete printing."
                )
            else:
                # For Linux/Mac, use lpr command
                try:
                    subprocess.run(['lpr', temp_filename], check=True)
                    self.logger.info(f"Bill {bill_number} sent to printer")
                    messagebox.showinfo("Print Sent", f"Bill {bill_number} has been sent to the printer.")
                except FileNotFoundError:
                    messagebox.showerror(
                        "Print Failed",
                        "Printing not supported on this system.\n"
                        "Please use 'Save to File' and print manually."
                    )
            
            # Clean up temp file after a delay (Windows may still be using it)
            self.root.after(5000, lambda: self._cleanup_temp_file(temp_filename))
            
        except Exception as e:
            self.logger.error(f"Failed to print bill: {e}")
            messagebox.showerror("Print Failed", f"Failed to print bill: {e}\n\nPlease use 'Save to File' instead.")
    
    def _cleanup_temp_file(self, filename):
        """Clean up temporary file."""
        try:
            import os
            if os.path.exists(filename):
                os.remove(filename)
        except Exception:
            pass  # Ignore cleanup errors
    
    def update_cart_display(self):
        """Update the cart display."""
        # Clear current display
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        
        # Add cart items
        for cart_item in self.cart.items:
            self.cart_tree.insert('', 'end', values=(
                cart_item.product_name,
                cart_item.quantity,
                f"Rs {cart_item.unit_price:.2f}",
                f"Rs {cart_item.line_total:.2f}"
            ))
    
    def update_totals_display(self):
        """Update the totals display."""
        totals = self.sales_service.calculate_totals(self.cart)
        
        self.subtotal_label.config(text=f"Subtotal: Rs {totals['subtotal']:.2f}")
        self.tax_label.config(text=f"Tax (0%): Rs {totals['tax_amount']:.2f}")
        self.total_label.config(text=f"TOTAL: Rs {totals['total']:.2f}")
    
    def handle_back_to_menu(self):
        """Handle back to main menu."""
        if not self.cart.is_empty():
            confirm = messagebox.askyesno(
                "Back to Main Menu",
                "Are you sure you want to go back to the main menu?\nYour current cart will be lost."
            )
        else:
            confirm = messagebox.askyesno(
                "Back to Main Menu",
                "Are you sure you want to go back to the main menu?"
            )
        
        if confirm:
            self.logger.info(f"User {self.session.user.username} returned to main menu")
            
            # Call logout callback if provided (it returns to main menu)
            if self.on_logout:
                self.on_logout()
            else:
                # Fallback to quit if no callback
                messagebox.showinfo("Back to Menu", "Returning to main menu")
                self.root.quit()
    
    def handle_logout(self):
        """Handle logout and exit application."""
        if not self.cart.is_empty():
            confirm = messagebox.askyesno(
                "Exit Application",
                "Are you sure you want to exit the application?\nYour current cart will be lost."
            )
        else:
            confirm = messagebox.askyesno(
                "Exit Application",
                "Are you sure you want to exit the application?"
            )
        
        if confirm:
            self.logger.info(f"User {self.session.user.username} exiting application")
            self.logger.info("Application closing")
            self.root.destroy()
    
    def initialize_payment_panel(self):
        """Initialize payment panel with current cart data."""
        # Update total display
        totals = self.sales_service.calculate_totals(self.cart)
        self.payment_total_label.config(text=f"Rs {totals['total']:.2f}")
        
        # Update quick amount buttons based on total
        self.update_quick_amounts(totals['total'])
        
        # Reset payment type to full
        self.payment_type_var.set("full")
        self.credit_section.pack_forget()
        
        # Reset payment method to Cash
        self.payment_method_var.set("Cash")
        
        # Update UI based on payment method
        self.on_payment_method_changed()
        
        # Set amount received to total (full payment default)
        self.payment_amount_entry.delete(0, tk.END)
        self.payment_amount_entry.insert(0, f"{totals['total']:.2f}")
        
        # Clear customer selection
        self.payment_customer_var.set('')
        self.selected_customer_id = None
        
        # Load customers into dropdown
        self.load_customers_to_dropdown()
        
        # Calculate initial change
        self.calculate_change()
        
        # Force canvas width update to prevent content cutoff
        self.payment_panel.update_idletasks()
        canvas_width = self.payment_canvas.winfo_width()
        if canvas_width > 1:  # Only update if canvas has been rendered
            self.payment_canvas.itemconfig(self.payment_canvas_window, width=canvas_width)
        
        # Update canvas scroll region to show all content
        self.payment_scrollable_frame.update_idletasks()
        self.payment_canvas.configure(scrollregion=self.payment_canvas.bbox("all"))
        
        # Scroll to top
        self.payment_canvas.yview_moveto(0)
        
        # Auto-focus on amount entry
        self.payment_amount_entry.focus_set()
        self.payment_amount_entry.select_range(0, tk.END)
    
    def update_quick_amounts(self, total):
        """Update quick amount buttons based on cart total."""
        from decimal import Decimal
        import math
        
        # Clear existing quick amount buttons (except the label)
        for widget in self.quick_amounts_frame.winfo_children():
            if isinstance(widget, tk.Button):
                widget.destroy()
        
        # Generate smart quick amounts based on total
        total_float = float(total)
        
        # Round up to nearest convenient amounts
        if total_float <= 100:
            # For small amounts: exact, +50, +100
            amounts = [
                math.ceil(total_float / 10) * 10,  # Round up to nearest 10
                math.ceil(total_float / 50) * 50 + 50,  # Round up to nearest 50 + 50
                math.ceil(total_float / 100) * 100 + 100  # Round up to nearest 100 + 100
            ]
        elif total_float <= 500:
            # For medium amounts: round to 50s and 100s
            amounts = [
                math.ceil(total_float / 50) * 50,  # Round up to nearest 50
                math.ceil(total_float / 100) * 100,  # Round up to nearest 100
                math.ceil(total_float / 100) * 100 + 100  # +100 more
            ]
        elif total_float <= 1000:
            # For larger amounts: round to 100s and 500s
            amounts = [
                math.ceil(total_float / 100) * 100,  # Round up to nearest 100
                math.ceil(total_float / 500) * 500,  # Round up to nearest 500
                math.ceil(total_float / 500) * 500 + 500  # +500 more
            ]
        else:
            # For very large amounts: round to 500s and 1000s
            amounts = [
                math.ceil(total_float / 500) * 500,  # Round up to nearest 500
                math.ceil(total_float / 1000) * 1000,  # Round up to nearest 1000
                math.ceil(total_float / 1000) * 1000 + 1000  # +1000 more
            ]
        
        # Remove duplicates and ensure they're greater than or equal to total
        amounts = sorted(set(a for a in amounts if a >= total_float))[:3]
        
        # If we don't have 3 amounts, add some defaults
        if len(amounts) < 3:
            base = amounts[-1] if amounts else math.ceil(total_float / 100) * 100
            while len(amounts) < 3:
                base += 100 if total_float <= 500 else 500
                amounts.append(base)
        
        # Create buttons for the calculated amounts
        for amount in amounts:
            btn = tk.Button(
                self.quick_amounts_frame,
                text=f"Rs {int(amount)}",
                command=lambda a=amount: self.set_quick_amount(a),
                bg='#E0E0E0',
                fg='#333333',
                font=('Arial', 9),
                padx=10,
                pady=3,
                cursor='hand2'
            )
            btn.pack(side='left', padx=2)
        
        # Rebind mousewheel to new buttons
        if hasattr(self, 'payment_mousewheel_handler'):
            self._bind_mousewheel_to_children(self.quick_amounts_frame, self.payment_mousewheel_handler)
    
    def toggle_credit_section(self):
        """Toggle visibility of credit sale section based on payment type."""
        if self.payment_type_var.get() == "credit":
            # Show credit section after payment type container
            self.credit_section.pack(fill='x', padx=15, pady=(5, 10), after=self.payment_type_container)
            # Clear amount received for partial payment
            self.payment_amount_entry.delete(0, tk.END)
            self.payment_amount_entry.insert(0, "0.00")
        else:
            # Hide credit section
            self.credit_section.pack_forget()
            # Set amount to full total
            totals = self.sales_service.calculate_totals(self.cart)
            self.payment_amount_entry.delete(0, tk.END)
            self.payment_amount_entry.insert(0, f"{totals['total']:.2f}")
        
        # Recalculate change
        self.calculate_change()
        
        # Update canvas scroll region after layout change (with delay to ensure layout is complete)
        self.payment_scrollable_frame.update_idletasks()
        self.payment_canvas.configure(scrollregion=self.payment_canvas.bbox("all"))
        
        # Rebind mousewheel to all widgets after UI change
        self._bind_mousewheel_to_children(self.payment_scrollable_frame, self.payment_mousewheel_handler)
        
        # Schedule another update after a short delay to catch any delayed rendering
        self.root.after(100, self._update_payment_scroll_region)
    
    def on_payment_method_changed(self):
        """Handle payment method change - show/hide quick amounts and change based on method."""
        payment_method = self.payment_method_var.get()
        
        if payment_method == "Cash":
            # Show quick amounts and change for cash payments
            self.quick_amounts_frame.pack(fill='x', padx=10, pady=(5, 10))
            self.change_label.pack(anchor='w', padx=10, pady=(5, 10))
            # Enable amount entry editing
            self.payment_amount_entry.config(state='normal')
        else:
            # Hide quick amounts and change for Card/Mobile payments
            self.quick_amounts_frame.pack_forget()
            self.change_label.pack_forget()
            # Set amount to exact total
            totals = self.sales_service.calculate_totals(self.cart)
            self.payment_amount_entry.delete(0, tk.END)
            self.payment_amount_entry.insert(0, f"{totals['total']:.2f}")
            # Disable amount entry editing for exact payment methods
            self.payment_amount_entry.config(state='readonly')
        
        # Update canvas scroll region after layout change
        self.payment_scrollable_frame.update_idletasks()
        self.payment_canvas.configure(scrollregion=self.payment_canvas.bbox("all"))
        
        # Rebind mousewheel to all widgets after UI change
        self._bind_mousewheel_to_children(self.payment_scrollable_frame, self.payment_mousewheel_handler)
    
    def _bind_mousewheel_to_children(self, widget, handler):
        """Recursively bind mousewheel event to widget and all its children."""
        try:
            widget.bind("<MouseWheel>", handler)
            for child in widget.winfo_children():
                self._bind_mousewheel_to_children(child, handler)
        except:
            pass
    
    def _update_payment_scroll_region(self):
        """Helper method to update payment canvas scroll region."""
        try:
            self.payment_scrollable_frame.update_idletasks()
            self.payment_canvas.configure(scrollregion=self.payment_canvas.bbox("all"))
        except Exception:
            pass  # Ignore if canvas is not available
    
    def load_customers_to_dropdown(self):
        """Load all customers into the dropdown."""
        try:
            customers = self.customer_service.list_customers()
            
            # Store customer mapping
            self.customer_map = {}
            customer_names = []
            
            # Add "Add New Customer" option at the top
            add_new_option = "➕ Add New Customer"
            customer_names.append(add_new_option)
            
            for customer in customers:
                display_name = f"{customer.name} ({customer.phone})"
                customer_names.append(display_name)
                self.customer_map[display_name] = customer
            
            # Update combobox values
            self.payment_customer_combo['values'] = customer_names
            
            # Clear selection
            self.payment_customer_var.set('')
            self.selected_customer_id = None
            
            self.logger.info(f"Loaded {len(customers)} customers to dropdown")
        
        except Exception as e:
            self.logger.error(f"Failed to load customers: {e}")
            messagebox.showerror("Error", f"Failed to load customers:\n{str(e)}")
    
    def on_customer_selected_from_dropdown(self, event=None):
        """Handle customer selection from dropdown."""
        selected_display_name = self.payment_customer_var.get()
        
        # Check if "Add New Customer" was selected
        if selected_display_name == "➕ Add New Customer":
            # Clear the selection first
            self.payment_customer_var.set('')
            self.selected_customer_id = None
            # Open add customer dialog
            self.open_add_customer_dialog()
            return
        
        if selected_display_name and selected_display_name in self.customer_map:
            customer = self.customer_map[selected_display_name]
            self.selected_customer_id = customer.customer_id
            self.logger.info(f"Selected customer {customer.name} (ID: {customer.customer_id}) for credit sale")
    
    def open_add_customer_dialog(self):
        """Open dialog to add a new customer."""
        from src.ui.add_customer_dialog import AddCustomerDialog
        
        dialog = AddCustomerDialog(self.root, self.customer_service)
        self.root.wait_window(dialog)
        
        # If customer was added, reload the dropdown
        if dialog.result:
            self.load_customers_to_dropdown()
            
            # Auto-select the newly added customer
            display_name = f"{dialog.result.name} ({dialog.result.phone})"
            self.payment_customer_var.set(display_name)
            self.selected_customer_id = dialog.result.customer_id
            self.logger.info(f"Auto-selected newly added customer: {dialog.result.name}")
    
    def set_quick_amount(self, amount):
        """Set the amount received to a quick amount value."""
        self.payment_amount_entry.delete(0, tk.END)
        self.payment_amount_entry.insert(0, f"{amount:.2f}")
        self.calculate_change()
    
    def calculate_change(self, event=None):
        """Calculate and display change based on amount received."""
        try:
            totals = self.sales_service.calculate_totals(self.cart)
            total = totals['total']
            
            amount_str = self.payment_amount_entry.get().strip()
            if not amount_str:
                amount_received = Decimal("0.00")
            else:
                amount_received = Decimal(amount_str)
            
            change = amount_received - total
            
            if change >= 0:
                self.change_label.config(
                    text=f"Change: Rs {change:.2f}",
                    fg='#1B5E20'
                )
            else:
                # Negative change means partial payment
                due = abs(change)
                self.change_label.config(
                    text=f"Due Payment: Rs {due:.2f}",
                    fg='#D32F2F'
                )
        
        except (InvalidOperation, ValueError):
            self.change_label.config(text="Change: Invalid amount", fg='#D32F2F')
    
    def confirm_payment(self):
        """Process the payment and complete the sale."""
        try:
            # Get payment details
            totals = self.sales_service.calculate_totals(self.cart)
            total = totals['total']
            
            payment_type = self.payment_type_var.get()
            payment_method = self.payment_method_var.get()
            
            # Get amount received
            try:
                amount_str = self.payment_amount_entry.get().strip()
                if not amount_str:
                    amount_received = Decimal("0.00")
                else:
                    amount_received = Decimal(amount_str)
            except (InvalidOperation, ValueError):
                messagebox.showerror("Invalid Amount", "Please enter a valid amount")
                return
            
            # Validate amount
            if amount_received < 0:
                messagebox.showerror("Invalid Amount", "Amount cannot be negative")
                return
            
            # Handle overpayment (change scenario)
            original_amount_received = amount_received  # Store original for bill display
            change_amount = Decimal("0.00")
            
            if amount_received > total:
                # Show change confirmation
                change_amount = amount_received - total
                confirm = messagebox.askyesno(
                    "Confirm Change",
                    f"Amount received: Rs {amount_received:.2f}\n"
                    f"Total: Rs {total:.2f}\n"
                    f"Change to return: Rs {change_amount:.2f}\n\n"
                    "Proceed with sale?"
                )
                if not confirm:
                    return
                # For full payment with change, set amount to total (change is handled separately)
                amount_received = total
            
            # Handle credit sale
            customer_id = None
            customer_name = "Walk-in Customer"
            
            if payment_type == "credit":
                # Validate customer selection from dropdown
                selected_display_name = self.payment_customer_var.get().strip()
                if not selected_display_name:
                    messagebox.showerror(
                        "Customer Required",
                        "Please select a customer for credit sale"
                    )
                    return
                
                # Ensure customer_map exists
                if not hasattr(self, 'customer_map'):
                    messagebox.showerror(
                        "Error",
                        "Customer list not loaded. Please click the refresh button."
                    )
                    return
                
                # Get customer name from the selected display name
                if selected_display_name in self.customer_map:
                    customer = self.customer_map[selected_display_name]
                    customer_name = customer.name
                    customer_id = customer.customer_id
                else:
                    messagebox.showerror(
                        "Invalid Selection",
                        "Please select a valid customer from the dropdown"
                    )
                    return
                
                # Validate partial payment amount
                if amount_received >= total:
                    messagebox.showwarning(
                        "Full Payment",
                        "Amount received covers the full total.\n"
                        "This will be processed as a full payment, not credit."
                    )
            
            # Process the sale
            sale = self.sales_service.process_sale(
                cart=self.cart,
                cashier=self.session.user,
                customer_name=customer_name,
                payment_type=payment_method,
                customer_id=customer_id,
                amount_paid=amount_received
            )
            
            # Generate bill
            bill_text = self.sales_service.generate_bill(sale)
            
            # Add received amount and change to bill if applicable
            if original_amount_received > sale.total:
                # Append received amount and change info to bill
                bill_lines = bill_text.split('\n')
                # Find where to insert (after the TOTAL line, before footer)
                insert_index = len(bill_lines) - 5  # Before footer messages
                bill_lines.insert(insert_index, "")
                bill_lines.insert(insert_index + 1, f"{'Amount Received':<39} Rs {original_amount_received:>8.2f}")
                bill_lines.insert(insert_index + 2, f"{'Change Returned':<39} Rs {change_amount:>8.2f}")
                bill_lines.insert(insert_index + 3, "─" * 50)
                bill_text = '\n'.join(bill_lines)
            
            # Reset cart
            self.cart = self.sales_service.create_cart()
            self.update_cart_display()
            self.update_totals_display()
            
            # Switch back to cart panel
            self.switch_to_cart_panel()
            
            # Show bill
            self.show_bill_dialog(bill_text, sale.bill_number)
            
            self.logger.info(f"Sale completed: {sale.bill_number}")
        
        except Exception as e:
            self.logger.error(f"Failed to complete sale: {e}")
            messagebox.showerror("Sale Failed", f"Failed to complete sale:\n{str(e)}")

    def open_customer_ledger(self):
        """Open the customer ledger view"""
        # Clear current view
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Create customer ledger view
        from src.ui.customer_ledger_view import CustomerLedgerView
        
        def on_back():
            # Clear ledger view
            for widget in self.root.winfo_children():
                widget.destroy()
            # Recreate cashier dashboard
            self.__init__(self.root, self.db_manager, self.config, self.session, self.on_logout)
        
        ledger_view = CustomerLedgerView(
            self.root,
            self.customer_service,
            self.session.user.user_id,
            on_back=on_back
        )
        ledger_view.pack(fill='both', expand=True)
