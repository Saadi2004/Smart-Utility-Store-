"""Product management view for CRUD operations."""
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation


class ProductManagementView:
    """View for managing products (CRUD operations)."""
    
    def __init__(self, parent, product_service, logger):
        """Initialize the product management view.
        
        Args:
            parent: Parent frame
            product_service: ProductService instance
            logger: Logger instance
        """
        self.parent = parent
        self.product_service = product_service
        self.logger = logger
        
        self.setup_ui()
        self.refresh_product_list()
    
    def setup_ui(self):
        """Setup the product management UI with professional styling."""
        # Main container
        main_frame = tk.Frame(self.parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Header section with title and actions
        header_frame = tk.Frame(main_frame)
        header_frame.pack(fill='x', pady=(0, 15))
        
        # Title
        title_label = tk.Label(
            header_frame,
            text="🏷️ Product Management",
            font=('Arial', 16, 'bold'),
            fg='#2C3E50'
        )
        title_label.pack(side='left')
        
        # Search section
        search_frame = tk.Frame(main_frame)
        search_frame.pack(fill='x', pady=(0, 15))
        
        # Search bar with modern styling
        search_container = tk.Frame(search_frame, bg='white', relief='solid', borderwidth=1)
        search_container.pack(side='left', fill='x', expand=True, padx=(0, 15))
        
        tk.Label(
            search_container,
            text="🔍",
            font=('Arial', 14),
            bg='white'
        ).pack(side='left', padx=(12, 8))
        
        self.search_entry = tk.Entry(
            search_container,
            font=('Arial', 10),
            relief='flat',
            bg='white',
            fg='#2C3E50',
            width=40
        )
        self.search_entry.pack(side='left', fill='x', expand=True, padx=(0, 8), ipady=8)
        self.search_entry.bind('<KeyRelease>', lambda e: self.handle_search())
        
        tk.Label(
            search_container,
            text="Search products...",
            font=('Arial', 9),
            bg='white',
            fg='#ADB5BD'
        ).pack(side='right', padx=(0, 12))
        
        # Action buttons - simple and clean
        action_buttons = tk.Frame(search_frame)
        action_buttons.pack(side='right')
        
        # Edit button - Navy Blue
        edit_btn = tk.Button(
            action_buttons,
            text="✏️ Edit",
            command=self.show_edit_product_dialog,
            bg='#2C3E50',
            fg='white',
            padx=15,
            pady=8,
            font=('Arial', 9, 'bold'),
            relief='flat',
            cursor='hand2'
        )
        edit_btn.pack(side='left', padx=(0, 8))
        
        # Delete button - Red outlined
        delete_btn = tk.Button(
            action_buttons,
            text="🗑️ Delete",
            command=self.handle_delete_product,
            bg='white',
            fg='#E74C3C',
            padx=15,
            pady=8,
            font=('Arial', 9),
            relief='solid',
            borderwidth=1,
            cursor='hand2'
        )
        delete_btn.pack(side='left')
        
        # Product Table Container
        table_container = tk.Frame(main_frame)
        table_container.pack(fill='both', expand=True)
        
        # Table header
        table_header = tk.Frame(table_container, bg='#F8F9FA')
        table_header.pack(fill='x', pady=(0, 2))
        
        tk.Label(
            table_header,
            text="Product Catalog",
            font=('Arial', 12, 'bold'),
            bg='#F8F9FA',
            fg='#2C3E50'
        ).pack(side='left', padx=8, pady=8)
        
        # Add Product button in catalog section
        add_btn = tk.Button(
            table_header,
            text="+ Add Product",
            command=self.show_add_product_dialog,
            bg='#27AE60',
            fg='white',
            font=('Arial', 9, 'bold'),
            padx=15,
            pady=6,
            relief='flat',
            cursor='hand2'
        )
        add_btn.pack(side='right', padx=8)
        
        # Scrollbars
        y_scrollbar = tk.Scrollbar(table_container)
        y_scrollbar.pack(side='right', fill='y')
        
        x_scrollbar = tk.Scrollbar(table_container, orient='horizontal')
        x_scrollbar.pack(side='bottom', fill='x')
        
        # Treeview with professional styling
        columns = ('ID', 'Name', 'Category', 'Cost', 'Sale Price', 'Profit%', 'Quantity', 'Description')
        self.product_tree = ttk.Treeview(
            table_container,
            columns=columns,
            show='headings',
            yscrollcommand=y_scrollbar.set,
            xscrollcommand=x_scrollbar.set,
            height=16
        )
        y_scrollbar.config(command=self.product_tree.yview)
        x_scrollbar.config(command=self.product_tree.xview)
        
        # Configure columns with better headers
        headers_config = {
            'ID': ('ID', 60, 'center'),
            'Name': ('Product Name', 180, 'w'),
            'Category': ('Category', 120, 'center'),
            'Cost': ('Cost Price', 100, 'e'),
            'Sale Price': ('Sale Price', 100, 'e'),
            'Profit%': ('Profit %', 80, 'center'),
            'Quantity': ('Stock', 80, 'center'),
            'Description': ('Description', 200, 'w')
        }
        
        for col, (header, width, anchor) in headers_config.items():
            self.product_tree.heading(col, text=header)
            self.product_tree.column(col, width=width, anchor=anchor)
        
        # Configure professional tags for alternating rows
        self.product_tree.tag_configure('evenrow', background='#F8F9FA')
        self.product_tree.tag_configure('oddrow', background='white')
        
        self.product_tree.pack(fill='both', expand=True, padx=8, pady=(0, 8))
        
        # Bind double-click to edit
        self.product_tree.bind('<Double-1>', lambda e: self.show_edit_product_dialog())
    
    def refresh_product_list(self):
        """Refresh the product list display with professional styling."""
        # Clear current items
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)
        
        try:
            # Get all products
            products = self.product_service.list_products()
            
            # Display products with alternating row colors
            for idx, product in enumerate(products):
                profit_margin = product.get_profit_margin()
                cost_display = f"Rs {product.cost_price:.2f}" if product.cost_price else "Rs 0.00"
                profit_display = f"{profit_margin:.1f}%"
                
                # Alternate row colors
                row_tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                
                self.product_tree.insert('', 'end', values=(
                    product.product_id,
                    product.name,
                    product.category or "Uncategorized",
                    cost_display,
                    f"Rs {product.price:.2f}",
                    profit_display,
                    product.quantity,
                    product.description[:40] + '...' if len(product.description or "") > 40 else (product.description or "")
                ), tags=(row_tag,))
        
        except Exception as e:
            self.logger.error(f"Failed to refresh product list: {e}")
            messagebox.showerror("Error", f"Failed to load products: {e}")
    
    def handle_search(self):
        """Handle product search with professional styling."""
        query = self.search_entry.get().strip()
        
        # Clear current items
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)
        
        if not query:
            self.refresh_product_list()
            return
        
        try:
            # Search products
            products = self.product_service.search_products(query)
            
            # Display results with alternating row colors
            for idx, product in enumerate(products):
                profit_margin = product.get_profit_margin()
                cost_display = f"Rs {product.cost_price:.2f}" if product.cost_price else "Rs 0.00"
                profit_display = f"{profit_margin:.1f}%"
                
                # Alternate row colors
                row_tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                
                self.product_tree.insert('', 'end', values=(
                    product.product_id,
                    product.name,
                    product.category or "Uncategorized",
                    cost_display,
                    f"Rs {product.price:.2f}",
                    profit_display,
                    product.quantity,
                    product.description[:40] + '...' if len(product.description or "") > 40 else (product.description or "")
                ), tags=(row_tag,))
        
        except Exception as e:
            self.logger.error(f"Search error: {e}")
            messagebox.showerror("Search Error", f"Failed to search products: {e}")
    
    def show_add_product_dialog(self):
        """Show dialog to add a new product."""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Add Product")
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Form fields
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill='both', expand=True)
        
        # Name
        tk.Label(form_frame, text="Product Name:*", anchor='w').grid(row=0, column=0, sticky='w', pady=5)
        name_entry = tk.Entry(form_frame, width=40)
        name_entry.grid(row=0, column=1, pady=5, sticky='ew')
        
        # Category
        tk.Label(form_frame, text="Category:*", anchor='w').grid(row=1, column=0, sticky='w', pady=5)
        category_entry = tk.Entry(form_frame, width=40)
        category_entry.grid(row=1, column=1, pady=5, sticky='ew')
        
        # Cost Price (what admin bought it for)
        tk.Label(form_frame, text="Cost Price:*", anchor='w').grid(row=2, column=0, sticky='w', pady=5)
        cost_price_frame = tk.Frame(form_frame)
        cost_price_frame.grid(row=2, column=1, pady=5, sticky='ew')
        tk.Label(cost_price_frame, text="Rs ", font=('Arial', 10)).pack(side='left')
        cost_price_entry = tk.Entry(cost_price_frame, width=15)
        cost_price_entry.pack(side='left', padx=(2, 5))
        tk.Label(cost_price_frame, text="(Purchase price)", font=('Arial', 8), fg='gray').pack(side='left')
        
        # Sale Price (what customers will pay)
        tk.Label(form_frame, text="Sale Price:*", anchor='w').grid(row=3, column=0, sticky='w', pady=5)
        sale_price_frame = tk.Frame(form_frame)
        sale_price_frame.grid(row=3, column=1, pady=5, sticky='ew')
        tk.Label(sale_price_frame, text="Rs ", font=('Arial', 10)).pack(side='left')
        price_entry = tk.Entry(sale_price_frame, width=15)
        price_entry.pack(side='left', padx=(2, 5))
        tk.Label(sale_price_frame, text="(Selling price)", font=('Arial', 8), fg='gray').pack(side='left')
        
        # Quantity
        tk.Label(form_frame, text="Initial Quantity:*", anchor='w').grid(row=4, column=0, sticky='w', pady=5)
        quantity_entry = tk.Entry(form_frame, width=40)
        quantity_entry.grid(row=4, column=1, pady=5, sticky='ew')
        quantity_entry.insert(0, "0")
        
        # Description
        tk.Label(form_frame, text="Description:", anchor='w').grid(row=5, column=0, sticky='nw', pady=5)
        description_text = tk.Text(form_frame, width=40, height=5)
        description_text.grid(row=5, column=1, pady=5, sticky='ew')
        
        form_frame.columnconfigure(1, weight=1)
        
        # Buttons
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)
        
        def save_product():
            name = name_entry.get().strip()
            category = category_entry.get().strip()
            cost_price_str = cost_price_entry.get().strip()
            price_str = price_entry.get().strip()
            quantity_str = quantity_entry.get().strip()
            description = description_text.get('1.0', 'end').strip()
            
            # Validate
            if not name or not category or not cost_price_str or not price_str or not quantity_str:
                messagebox.showerror("Validation Error", "Please fill all required fields")
                return
            
            try:
                cost_price = Decimal(cost_price_str)
                price = Decimal(price_str)
                quantity = int(quantity_str)
                
                # Validate cost price vs sale price
                if cost_price < 0:
                    messagebox.showerror("Validation Error", "Cost price cannot be negative")
                    return
                
                if price <= 0:
                    messagebox.showerror("Validation Error", "Sale price must be greater than zero")
                    return
                
                if cost_price > price:
                    messagebox.showwarning("Warning", "Cost price is higher than sale price. This will result in a loss!")
                
                # Create product object
                from src.models.product import Product
                product = Product(
                    name=name,
                    category=category,
                    cost_price=cost_price,
                    price=price,
                    quantity=quantity,
                    description=description
                )
                
                # Create product
                created_product = self.product_service.create_product(product)
                
                profit_margin = created_product.get_profit_margin()
                self.logger.info(f"Product created: {created_product.product_id}, Profit margin: {profit_margin:.1f}%")
                messagebox.showinfo("Success", f"Product '{name}' created successfully!\nProfit Margin: {profit_margin:.1f}%")
                dialog.destroy()
                self.refresh_product_list()
            
            except (ValueError, InvalidOperation) as e:
                messagebox.showerror("Validation Error", "Cost price and sale price must be valid numbers, quantity must be an integer")
            except Exception as e:
                self.logger.error(f"Failed to create product: {e}")
                messagebox.showerror("Error", f"Failed to create product: {e}")
        
        save_btn = tk.Button(btn_frame, text="Save", command=save_product, bg='#4CAF50', fg='white', padx=20, pady=5)
        save_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="Cancel", command=dialog.destroy, bg='#757575', fg='white', padx=20, pady=5)
        cancel_btn.pack(side='left', padx=5)
        
        name_entry.focus()
        
        # Auto-size dialog to fit content
        dialog.update_idletasks()
        width = dialog.winfo_reqwidth() + 40
        height = dialog.winfo_reqheight() + 20
        dialog.geometry(f"{width}x{height}")
        dialog.minsize(width, height)
    
    def show_edit_product_dialog(self):
        """Show dialog to edit selected product."""
        selection = self.product_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a product to edit")
            return
        
        # Get product ID
        item = self.product_tree.item(selection[0])
        product_id = int(item['values'][0])
        
        try:
            product = self.product_service.get_product(product_id)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load product: {e}")
            return
        
        # Create dialog
        dialog = tk.Toplevel(self.parent)
        dialog.title("Edit Product")
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Form fields
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill='both', expand=True)
        
        # Name
        tk.Label(form_frame, text="Product Name:*", anchor='w').grid(row=0, column=0, sticky='w', pady=5)
        name_entry = tk.Entry(form_frame, width=40)
        name_entry.grid(row=0, column=1, pady=5, sticky='ew')
        name_entry.insert(0, product.name)
        
        # Category
        tk.Label(form_frame, text="Category:*", anchor='w').grid(row=1, column=0, sticky='w', pady=5)
        category_entry = tk.Entry(form_frame, width=40)
        category_entry.grid(row=1, column=1, pady=5, sticky='ew')
        category_entry.insert(0, product.category)
        
        # Cost Price
        tk.Label(form_frame, text="Cost Price:*", anchor='w').grid(row=2, column=0, sticky='w', pady=5)
        cost_price_frame = tk.Frame(form_frame)
        cost_price_frame.grid(row=2, column=1, pady=5, sticky='ew')
        tk.Label(cost_price_frame, text="Rs ", font=('Arial', 10)).pack(side='left')
        cost_price_entry = tk.Entry(cost_price_frame, width=15)
        cost_price_entry.pack(side='left', padx=(2, 5))
        cost_price_entry.insert(0, str(product.cost_price if product.cost_price else "0.00"))
        tk.Label(cost_price_frame, text="(Purchase price)", font=('Arial', 8), fg='gray').pack(side='left')
        
        # Sale Price
        tk.Label(form_frame, text="Sale Price:*", anchor='w').grid(row=3, column=0, sticky='w', pady=5)
        sale_price_frame = tk.Frame(form_frame)
        sale_price_frame.grid(row=3, column=1, pady=5, sticky='ew')
        tk.Label(sale_price_frame, text="Rs ", font=('Arial', 10)).pack(side='left')
        price_entry = tk.Entry(sale_price_frame, width=15)
        price_entry.pack(side='left', padx=(2, 5))
        price_entry.insert(0, str(product.price))
        tk.Label(sale_price_frame, text="(Selling price)", font=('Arial', 8), fg='gray').pack(side='left')
        
        # Current profit margin display
        current_margin = product.get_profit_margin()
        margin_label = tk.Label(form_frame, text=f"Current Profit Margin: {current_margin:.1f}%", 
                               font=('Arial', 9, 'bold'), 
                               fg='#4CAF50' if current_margin > 0 else '#f44336')
        margin_label.grid(row=3, column=1, sticky='e', padx=(0, 5))
        
        # Quantity (read-only, use inventory management)
        tk.Label(form_frame, text="Current Quantity:", anchor='w').grid(row=4, column=0, sticky='w', pady=5)
        quantity_label = tk.Label(form_frame, text=str(product.quantity), anchor='w', fg='gray')
        quantity_label.grid(row=4, column=1, pady=5, sticky='w')
        tk.Label(form_frame, text="(Use Inventory tab to adjust)", font=('Arial', 8), fg='gray').grid(row=4, column=1, sticky='e')
        
        # Description
        tk.Label(form_frame, text="Description:", anchor='w').grid(row=5, column=0, sticky='nw', pady=5)
        description_text = tk.Text(form_frame, width=40, height=5)
        description_text.grid(row=5, column=1, pady=5, sticky='ew')
        description_text.insert('1.0', product.description)
        
        form_frame.columnconfigure(1, weight=1)
        
        # Buttons
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)
        
        def update_product():
            name = name_entry.get().strip()
            category = category_entry.get().strip()
            cost_price_str = cost_price_entry.get().strip()
            price_str = price_entry.get().strip()
            description = description_text.get('1.0', 'end').strip()
            
            # Validate
            if not name or not category or not cost_price_str or not price_str:
                messagebox.showerror("Validation Error", "Please fill all required fields")
                return
            
            try:
                cost_price = Decimal(cost_price_str)
                price = Decimal(price_str)
                
                # Validate
                if cost_price < 0:
                    messagebox.showerror("Validation Error", "Cost price cannot be negative")
                    return
                
                if price <= 0:
                    messagebox.showerror("Validation Error", "Sale price must be greater than zero")
                    return
                
                if cost_price > price:
                    messagebox.showwarning("Warning", "Cost price is higher than sale price. This will result in a loss!")
                
                # Create updated product object
                from src.models.product import Product
                updated_product_obj = Product(
                    product_id=product_id,
                    name=name,
                    category=category,
                    cost_price=cost_price,
                    price=price,
                    quantity=product.quantity,  # Keep existing quantity
                    description=description
                )
                
                # Update product
                self.product_service.update_product(updated_product_obj)
                
                profit_margin = updated_product_obj.get_profit_margin()
                self.logger.info(f"Product updated: {product_id}, Profit margin: {profit_margin:.1f}%")
                messagebox.showinfo("Success", f"Product '{name}' updated successfully!\nProfit Margin: {profit_margin:.1f}%")
                dialog.destroy()
                self.refresh_product_list()
            
            except (ValueError, InvalidOperation) as e:
                messagebox.showerror("Validation Error", "Cost price and sale price must be valid numbers")
            except Exception as e:
                self.logger.error(f"Failed to update product: {e}")
                messagebox.showerror("Error", f"Failed to update product: {e}")
        
        save_btn = tk.Button(btn_frame, text="Update", command=update_product, bg='#FF9800', fg='white', padx=20, pady=5)
        save_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="Cancel", command=dialog.destroy, bg='#757575', fg='white', padx=20, pady=5)
        cancel_btn.pack(side='left', padx=5)
        
        name_entry.focus()
        
        # Auto-size dialog to fit content
        dialog.update_idletasks()
        width = dialog.winfo_reqwidth() + 40
        height = dialog.winfo_reqheight() + 20
        dialog.geometry(f"{width}x{height}")
        dialog.minsize(width, height)
    
    def handle_delete_product(self):
        """Handle product deletion."""
        selection = self.product_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a product to delete")
            return
        
        # Get product info
        item = self.product_tree.item(selection[0])
        product_id = int(item['values'][0])
        product_name = item['values'][1]
        
        # Confirm deletion
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete '{product_name}'?\n\nThis action cannot be undone."
        )
        
        if not confirm:
            return
        
        try:
            self.product_service.delete_product(product_id)
            self.logger.info(f"Product deleted: {product_id}")
            messagebox.showinfo("Success", f"Product '{product_name}' deleted successfully!")
            self.refresh_product_list()
        
        except Exception as e:
            self.logger.error(f"Failed to delete product: {e}")
            messagebox.showerror("Error", f"Failed to delete product: {e}")
