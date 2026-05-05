"""Inventory management view."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog


class InventoryView:
    """View for managing inventory and stock levels."""
    
    def __init__(self, parent, product_service, inventory_service, logger):
        """Initialize the inventory view.
        
        Args:
            parent: Parent frame
            product_service: ProductService instance
            inventory_service: InventoryService instance
            logger: Logger instance
        """
        self.parent = parent
        self.product_service = product_service
        self.inventory_service = inventory_service
        self.logger = logger
        
        self.setup_ui()
        self.refresh_inventory_list()
    
    def setup_ui(self):
        """Setup the inventory management UI with professional styling."""
        # Main container
        main_frame = tk.Frame(self.parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Header section with title and actions
        header_frame = tk.Frame(main_frame)
        header_frame.pack(fill='x', pady=(0, 15))
        
        # Title
        title_label = tk.Label(
            header_frame,
            text="📦 Inventory Management",
            font=('Arial', 16, 'bold'),
            fg='#2C3E50'
        )
        title_label.pack(side='left')
        
        # Header action buttons
        header_actions = tk.Frame(header_frame)
        header_actions.pack(side='right')
        
        # Refresh button - Navy Blue
        refresh_btn = tk.Button(
            header_actions,
            text="🔄 Refresh",
            command=self.refresh_inventory_list,
            bg='#2C3E50',
            fg='white',
            padx=15,
            pady=6,
            font=('Arial', 9, 'bold'),
            relief='flat',
            cursor='hand2'
        )
        refresh_btn.pack(side='left', padx=(0, 8))
        
        # Adjust Stock button - Outlined
        adjust_btn = tk.Button(
            header_actions,
            text="📝 Adjust Stock",
            command=self.show_adjust_stock_dialog,
            bg='white',
            fg='#2C3E50',
            padx=15,
            pady=6,
            font=('Arial', 9),
            relief='solid',
            borderwidth=1,
            cursor='hand2'
        )
        adjust_btn.pack(side='left')
        
        # Inventory Summary - Compact KPI Cards
        summary_frame = tk.Frame(main_frame, bg='#F8F9FA')
        summary_frame.pack(fill='x', pady=(0, 10))
        
        # Summary header
        summary_header = tk.Frame(summary_frame, bg='#F8F9FA')
        summary_header.pack(fill='x', padx=15, pady=(8, 5))
        
        tk.Label(
            summary_header,
            text="Inventory Overview",
            font=('Arial', 10, 'bold'),
            bg='#F8F9FA',
            fg='#2C3E50'
        ).pack(side='left')
        
        # Compact KPI Cards Container - Single Row
        cards_container = tk.Frame(summary_frame, bg='#F8F9FA')
        cards_container.pack(fill='x', padx=15, pady=(0, 8))
        
        # Helper function to create compact KPI card
        def create_compact_kpi_card(parent, icon, label_text, value_var_name, color):
            card = tk.Frame(parent, bg='white', relief='solid', borderwidth=1)
            card.pack(side='left', fill='both', expand=True, padx=2)
            
            inner = tk.Frame(card, bg='white')
            inner.pack(fill='both', expand=True, padx=8, pady=6)
            
            # Icon and label row
            top_row = tk.Frame(inner, bg='white')
            top_row.pack(fill='x')
            
            tk.Label(
                top_row,
                text=icon,
                font=('Arial', 12),
                bg='white',
                fg=color
            ).pack(side='left', padx=(0, 4))
            
            tk.Label(
                top_row,
                text=label_text,
                font=('Arial', 7),
                bg='white',
                fg='#6C757D'
            ).pack(side='left')
            
            # Value label
            value_label = tk.Label(
                inner,
                text="Rs 0.00" if "Rs" in label_text or "Value" in label_text or "Profit" in label_text else "0",
                font=('Arial', 11, 'bold'),
                bg='white',
                fg='#2C3E50'
            )
            value_label.pack(anchor='w', pady=(2, 0))
            
            setattr(self, value_var_name, value_label)
            return card
        
        # Single row with all KPIs
        create_compact_kpi_card(cards_container, "💰", "Investment", "total_cost_label", "#E67E22")
        create_compact_kpi_card(cards_container, "💎", "Potential Revenue", "total_sale_label", "#27AE60")
        create_compact_kpi_card(cards_container, "📈", "Expected Profit", "potential_profit_label", "#3498DB")
        create_compact_kpi_card(cards_container, "📊", "Margin %", "profit_margin_label", "#9B59B6")
        create_compact_kpi_card(cards_container, "📦", "Total Items", "total_items_label", "#34495E")
        create_compact_kpi_card(cards_container, "🏷️", "Products", "total_products_label", "#16A085")
        create_compact_kpi_card(cards_container, "⚠️", "Low Stock", "low_stock_count_label", "#E74C3C")
        create_compact_kpi_card(cards_container, "❌", "Out of Stock", "out_of_stock_count_label", "#C0392B")
        
        # Search and Filter Section
        filter_frame = tk.Frame(main_frame)
        filter_frame.pack(fill='x', pady=(0, 10))
        
        # Search bar with modern styling
        search_container = tk.Frame(filter_frame, bg='white', relief='solid', borderwidth=1)
        search_container.pack(side='left', fill='x', expand=True, padx=(0, 15))
        
        tk.Label(
            search_container,
            text="🔍",
            font=('Arial', 14),
            bg='white'
        ).pack(side='left', padx=(12, 8))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.filter_inventory())
        
        search_entry = tk.Entry(
            search_container,
            textvariable=self.search_var,
            font=('Arial', 10),
            relief='flat',
            bg='white',
            fg='#2C3E50',
            width=30
        )
        search_entry.pack(side='left', fill='x', expand=True, padx=(0, 8), ipady=6)
        
        tk.Label(
            search_container,
            text="Search products...",
            font=('Arial', 9),
            bg='white',
            fg='#ADB5BD'
        ).pack(side='right', padx=(0, 12))
        
        # Filter buttons
        filter_buttons = tk.Frame(filter_frame)
        filter_buttons.pack(side='right')
        
        # Status filter variable
        self.status_filter = tk.StringVar(value="All")
        
        # Filter button styles
        filter_options = [
            ("All", "#6C757D"),
            ("In Stock", "#28A745"),
            ("Low Stock", "#FFC107"),
            ("Out of Stock", "#DC3545")
        ]
        
        for status, color in filter_options:
            btn = tk.Radiobutton(
                filter_buttons,
                text=status,
                variable=self.status_filter,
                value=status,
                font=('Arial', 9),
                bg='white',
                fg=color,
                selectcolor='white',
                activebackground='#F8F9FA',
                command=self.filter_inventory,
                relief='solid',
                borderwidth=1,
                padx=12,
                pady=4
            )
            btn.pack(side='left', padx=2)
        
        # Inventory Table Container
        table_container = tk.Frame(main_frame)
        table_container.pack(fill='both', expand=True)
        
        # Table header
        table_header = tk.Frame(table_container, bg='#F8F9FA')
        table_header.pack(fill='x', pady=(0, 2))
        
        tk.Label(
            table_header,
            text="Product Inventory",
            font=('Arial', 12, 'bold'),
            bg='#F8F9FA',
            fg='#2C3E50'
        ).pack(side='left', padx=8, pady=8)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(table_container)
        scrollbar.pack(side='right', fill='y')
        
        # Treeview with professional styling
        columns = ('ID', 'Name', 'Category', 'Quantity', 'Cost Price', 'Sale Price', 'Value', 'Status')
        self.inventory_tree = ttk.Treeview(
            table_container,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set,
            height=18
        )
        scrollbar.config(command=self.inventory_tree.yview)
        
        # Configure columns with better headers
        headers_config = {
            'ID': ('ID', 60, 'center'),
            'Name': ('Product Name', 200, 'w'),
            'Category': ('Category', 120, 'center'),
            'Quantity': ('Stock Qty', 100, 'center'),
            'Cost Price': ('Cost Price', 100, 'e'),
            'Sale Price': ('Sale Price', 100, 'e'),
            'Value': ('Stock Value', 120, 'e'),
            'Status': ('Status', 100, 'center')
        }
        
        for col, (header, width, anchor) in headers_config.items():
            self.inventory_tree.heading(col, text=header)
            self.inventory_tree.column(col, width=width, anchor=anchor)
        
        # Configure professional tags for status
        self.inventory_tree.tag_configure('out_of_stock', background='#FADBD8', foreground='#C0392B')
        self.inventory_tree.tag_configure('low_stock', background='#FCF3CF', foreground='#D68910')
        self.inventory_tree.tag_configure('in_stock', background='#D5F4E6', foreground='#27AE60')
        self.inventory_tree.tag_configure('evenrow', background='#F8F9FA')
        self.inventory_tree.tag_configure('oddrow', background='white')
        
        self.inventory_tree.pack(fill='both', expand=True, padx=8, pady=(0, 8))
        
        # Store all products for filtering
        self.all_products = []
        
        # Bind double-click to adjust stock
        self.inventory_tree.bind('<Double-1>', lambda e: self.show_adjust_stock_dialog())
    
    def refresh_inventory_list(self):
        """Refresh the inventory list display with professional styling."""
        try:
            # Get all products
            products = self.product_service.list_products()
            self.all_products = products  # Store for filtering
            
            # Calculate inventory totals
            total_cost_value = 0
            total_sale_value = 0
            total_quantity = 0  # Total quantity of all items
            total_products = len(products)  # Number of different products
            low_stock_count = 0
            out_of_stock_count = 0
            
            # Calculate totals
            for product in products:
                quantity = product.quantity
                
                # Add to total quantity (this is the total items count)
                total_quantity += quantity
                
                # Calculate cost value (cost_price * quantity)
                if product.cost_price and quantity > 0:
                    product_cost_value = product.cost_price * quantity
                    total_cost_value += product_cost_value
                
                # Calculate sale value (price * quantity)
                if product.price and quantity > 0:
                    product_sale_value = product.price * quantity
                    total_sale_value += product_sale_value
                
                # Count stock status
                if quantity == 0:
                    out_of_stock_count += 1
                elif quantity < 10:
                    low_stock_count += 1
            
            # Calculate potential profit and margin
            potential_profit = total_sale_value - total_cost_value
            profit_margin = (potential_profit / total_cost_value * 100) if total_cost_value > 0 else 0
            
            # Update KPI cards with professional formatting
            self.total_cost_label.config(text=f"Rs {total_cost_value:,.0f}")
            self.total_sale_label.config(text=f"Rs {total_sale_value:,.0f}")
            self.potential_profit_label.config(text=f"Rs {potential_profit:,.0f}")
            self.profit_margin_label.config(text=f"{profit_margin:.1f}%")
            self.total_items_label.config(text=f"{total_quantity:,}")  # This is the total quantity
            self.total_products_label.config(text=f"{total_products}")  # This is the number of different products
            self.low_stock_count_label.config(text=f"{low_stock_count}")
            self.out_of_stock_count_label.config(text=f"{out_of_stock_count}")
            
            # Display products in table
            self.display_products(products)
        
        except Exception as e:
            self.logger.error(f"Failed to refresh inventory list: {e}")
            messagebox.showerror("Error", f"Failed to load inventory: {e}")
    
    def display_products(self, products):
        """Display products in the treeview with professional styling."""
        # Clear current items
        for item in self.inventory_tree.get_children():
            self.inventory_tree.delete(item)
        
        # Display products with alternating row colors and status styling
        for idx, product in enumerate(products):
            quantity = product.quantity
            
            # Calculate stock value
            stock_value = (product.price * quantity) if product.price and quantity > 0 else 0
            
            # Determine status and tag
            if quantity == 0:
                status = "Out of Stock"
                status_tag = 'out_of_stock'
            elif quantity < 10:
                status = "Low Stock"
                status_tag = 'low_stock'
            else:
                status = "In Stock"
                status_tag = 'in_stock'
            
            # Alternate row colors
            row_tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            
            # Combine tags
            tags = (status_tag, row_tag)
            
            self.inventory_tree.insert('', 'end', values=(
                product.product_id,
                product.name,
                product.category or "Uncategorized",
                quantity,
                f"Rs {product.cost_price:.2f}" if product.cost_price else "Rs 0.00",
                f"Rs {product.price:.2f}" if product.price else "Rs 0.00",
                f"Rs {stock_value:.2f}",
                status
            ), tags=tags)
    
    def filter_inventory(self):
        """Filter inventory based on search query and status filter."""
        search_query = self.search_var.get().lower().strip()
        status_filter = self.status_filter.get()
        
        # Filter products
        filtered_products = []
        
        for product in self.all_products:
            # Apply search filter
            if search_query:
                if not (search_query in product.name.lower() or 
                       search_query in (product.category or "").lower()):
                    continue
            
            # Apply status filter
            if status_filter != "All":
                quantity = product.quantity
                if status_filter == "In Stock" and quantity < 10:
                    continue
                elif status_filter == "Low Stock" and (quantity == 0 or quantity >= 10):
                    continue
                elif status_filter == "Out of Stock" and quantity > 0:
                    continue
            
            filtered_products.append(product)
        
        # Display filtered products
        self.display_products(filtered_products)
    
    def show_adjust_stock_dialog(self):
        """Show dialog to adjust stock for selected product."""
        selection = self.inventory_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a product to adjust stock")
            return
        
        # Get product info
        item = self.inventory_tree.item(selection[0])
        product_id = int(item['values'][0])
        product_name = item['values'][1]
        current_quantity = int(item['values'][3])
        
        # Create dialog
        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Adjust Stock - {product_name}")
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Form
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill='both', expand=True)
        
        tk.Label(
            form_frame,
            text=f"Product: {product_name}",
            font=('Arial', 11, 'bold')
        ).pack(pady=(0, 10))
        
        tk.Label(
            form_frame,
            text=f"Current Stock: {current_quantity}",
            font=('Arial', 10)
        ).pack(pady=(0, 20))
        
        # Adjustment type
        tk.Label(form_frame, text="Adjustment Type:").pack(anchor='w')
        adjustment_var = tk.StringVar(value="add")
        
        radio_frame = tk.Frame(form_frame)
        radio_frame.pack(fill='x', pady=5)
        
        tk.Radiobutton(
            radio_frame,
            text="Add Stock",
            variable=adjustment_var,
            value="add"
        ).pack(side='left', padx=(0, 20))
        
        tk.Radiobutton(
            radio_frame,
            text="Remove Stock",
            variable=adjustment_var,
            value="remove"
        ).pack(side='left')
        
        # Quantity
        tk.Label(form_frame, text="Quantity:").pack(anchor='w', pady=(10, 0))
        quantity_entry = tk.Entry(form_frame, width=20)
        quantity_entry.pack(fill='x', pady=5)
        quantity_entry.focus()
        
        # Buttons
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)
        
        def apply_adjustment():
            try:
                quantity = int(quantity_entry.get().strip())
                if quantity <= 0:
                    raise ValueError("Quantity must be positive")
                
                adjustment_type = adjustment_var.get()
                
                # Calculate quantity change (delta)
                if adjustment_type == "add":
                    quantity_change = quantity
                else:
                    quantity_change = -quantity
                    if current_quantity + quantity_change < 0:
                        messagebox.showerror("Error", "Cannot remove more stock than available")
                        return
                
                # Update stock with the change amount
                self.inventory_service.update_stock(product_id, quantity_change)
                
                new_quantity = current_quantity + quantity_change
                self.logger.info(f"Stock adjusted for product {product_id}: {current_quantity} -> {new_quantity}")
                messagebox.showinfo("Success", f"Stock updated successfully!\nNew quantity: {new_quantity}")
                dialog.destroy()
                self.refresh_inventory_list()
            
            except ValueError as e:
                messagebox.showerror("Validation Error", "Please enter a valid positive quantity")
            except Exception as e:
                self.logger.error(f"Failed to adjust stock: {e}")
                messagebox.showerror("Error", f"Failed to adjust stock: {e}")
        
        save_btn = tk.Button(btn_frame, text="Apply", command=apply_adjustment, bg='#FF9800', fg='white', padx=20, pady=5)
        save_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="Cancel", command=dialog.destroy, bg='#757575', fg='white', padx=20, pady=5)
        cancel_btn.pack(side='left', padx=5)
        
        # Auto-size dialog to fit content
        dialog.update_idletasks()
        width = dialog.winfo_reqwidth() + 40
        height = dialog.winfo_reqheight() + 20
        dialog.geometry(f"{width}x{height}")
        dialog.minsize(width, height)
    
    def show_low_stock(self):
        """Filter to show only low stock products using the new filter system."""
        # Set the status filter to "Low Stock"
        self.status_filter.set("Low Stock")
        # Clear search to show all low stock items
        self.search_var.set("")
        # Apply the filter
        self.filter_inventory()
        
        # Count low stock items for user feedback
        low_stock_count = sum(1 for product in self.all_products 
                             if 0 < product.quantity < 10)
        out_of_stock_count = sum(1 for product in self.all_products 
                                if product.quantity == 0)
        
        if low_stock_count == 0 and out_of_stock_count == 0:
            messagebox.showinfo("Stock Status", "Great! No low stock or out of stock items found.")
            # Reset to show all items
            self.status_filter.set("All")
            self.filter_inventory()
        else:
            message = f"Found {low_stock_count} low stock items"
            if out_of_stock_count > 0:
                message += f" and {out_of_stock_count} out of stock items"
            messagebox.showinfo("Low Stock Alert", message)
