"""Sales processing service"""
from typing import Optional
from datetime import datetime
from decimal import Decimal
from src.models.cart import Cart, CartItem
from src.models.sale import Sale, SaleItem
from src.models.user import User
from src.database.product_repository import ProductRepository
from src.database.sale_repository import SaleRepository
from src.services.inventory_service import InventoryService
from src.services.bill_formatter import BillFormatter
from src.config import Config
from src.exceptions import ValidationError, BusinessLogicError


class SalesService:
    """Service for sales processing operations"""
    
    def __init__(
        self,
        product_repository: ProductRepository,
        sale_repository: SaleRepository,
        inventory_service: InventoryService,
        customer_service=None,  # Optional CustomerService for credit sales
        config: Optional[Config] = None
    ):
        """
        Initialize the SalesService.
        
        Args:
            product_repository: ProductRepository instance for product operations
            sale_repository: SaleRepository instance for sale operations
            inventory_service: InventoryService instance for inventory operations
            customer_service: Optional CustomerService instance for credit sales
            config: Optional Config instance for bill formatting
        """
        self.product_repository = product_repository
        self.sale_repository = sale_repository
        self.inventory_service = inventory_service
        self.customer_service = customer_service
        self._bill_counter = self._get_next_bill_number()
        
        # Initialize bill formatter if config provided
        if config:
            self.bill_formatter = BillFormatter(config)
        else:
            self.bill_formatter = None
    
    def _get_next_bill_number(self) -> int:
        """
        Get the next bill number by checking the last sale.
        
        Returns:
            Next bill number as integer
        """
        try:
            all_sales = self.sale_repository.get_all()
            if not all_sales:
                return 1
            
            # Extract numeric part from bill numbers and find max
            max_bill_num = 0
            for sale in all_sales:
                try:
                    # Assuming bill numbers are like "BILL-0001"
                    num_part = int(sale.bill_number.split('-')[-1])
                    max_bill_num = max(max_bill_num, num_part)
                except (ValueError, IndexError):
                    continue
            
            return max_bill_num + 1
        except Exception:
            return 1
    
    def create_cart(self) -> Cart:
        """
        Initialize a new shopping cart.
        
        Returns:
            New empty Cart instance
        """
        return Cart()
    
    def add_to_cart(self, cart: Cart, product_id: int, quantity: int) -> Cart:
        """
        Add a product to the cart with stock validation.
        
        Args:
            cart: Cart instance to add to
            product_id: ID of the product to add
            quantity: Quantity to add
        
        Returns:
            Updated cart
        
        Raises:
            ValidationError: If product_id or quantity is invalid
            BusinessLogicError: If product doesn't exist or insufficient stock
        """
        if cart is None:
            raise ValidationError("cart", "Cart cannot be None")
        
        if product_id is None or product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        if quantity is None or quantity <= 0:
            raise ValidationError("quantity", "Quantity must be a positive integer")
        
        # Get product details
        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise BusinessLogicError(f"Product with ID {product_id} does not exist")
        
        # Calculate total quantity if product already in cart
        existing_quantity = 0
        for item in cart.items:
            if item.product_id == product_id:
                existing_quantity = item.quantity
                break
        
        total_requested = existing_quantity + quantity
        
        # Check stock availability
        if not self.inventory_service.check_availability(product_id, total_requested):
            raise BusinessLogicError(
                f"Insufficient stock for {product.name}. "
                f"Available: {product.quantity}, Requested: {total_requested}"
            )
        
        # Create cart item and add to cart
        cart_item = CartItem(
            product_id=product.product_id,
            product_name=product.name,
            unit_price=product.price,
            quantity=quantity
        )
        
        cart.add_item(cart_item)
        
        return cart

    def remove_from_cart(self, cart: Cart, product_id: int) -> Cart:
        """
        Remove a product from the cart.
        
        Args:
            cart: Cart instance to remove from
            product_id: ID of the product to remove
        
        Returns:
            Updated cart
        
        Raises:
            ValidationError: If cart or product_id is invalid
            BusinessLogicError: If product not in cart
        """
        if cart is None:
            raise ValidationError("cart", "Cart cannot be None")
        
        if product_id is None or product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        if not cart.remove_item(product_id):
            raise BusinessLogicError(f"Product with ID {product_id} not found in cart")
        
        return cart
    
    def update_cart_item(self, cart: Cart, product_id: int, quantity: int) -> Cart:
        """
        Update the quantity of a product in the cart.
        
        Args:
            cart: Cart instance to update
            product_id: ID of the product to update
            quantity: New quantity
        
        Returns:
            Updated cart
        
        Raises:
            ValidationError: If cart, product_id, or quantity is invalid
            BusinessLogicError: If product not in cart or insufficient stock
        """
        if cart is None:
            raise ValidationError("cart", "Cart cannot be None")
        
        if product_id is None or product_id <= 0:
            raise ValidationError("product_id", "Product ID must be a positive integer")
        
        if quantity is None or quantity <= 0:
            raise ValidationError("quantity", "Quantity must be a positive integer")
        
        # Check if product exists in cart
        found = False
        for item in cart.items:
            if item.product_id == product_id:
                found = True
                break
        
        if not found:
            raise BusinessLogicError(f"Product with ID {product_id} not found in cart")
        
        # Check stock availability for new quantity
        if not self.inventory_service.check_availability(product_id, quantity):
            product = self.product_repository.get_by_id(product_id)
            raise BusinessLogicError(
                f"Insufficient stock for {product.name}. "
                f"Available: {product.quantity}, Requested: {quantity}"
            )
        
        cart.update_item_quantity(product_id, quantity)
        
        return cart
    
    def calculate_totals(self, cart: Cart) -> dict:
        """
        Calculate cart totals (subtotal, tax, total).
        
        Args:
            cart: Cart instance to calculate totals for
        
        Returns:
            Dictionary with 'subtotal', 'tax_amount', and 'total' keys
        
        Raises:
            ValidationError: If cart is invalid
        """
        if cart is None:
            raise ValidationError("cart", "Cart cannot be None")
        
        return {
            'subtotal': cart.subtotal,
            'tax_amount': cart.tax_amount,
            'total': cart.total
        }
    
    def process_sale(
        self,
        cart: Cart,
        cashier: User,
        customer_name: str = "Walk-in Customer",
        payment_type: str = "Cash",
        customer_id: Optional[int] = None,
        amount_paid: Optional[Decimal] = None
    ) -> Sale:
        """
        Complete a sale transaction: create sale record, update inventory, handle credit sales.
        
        This method performs the following operations in a transaction:
        1. Validates cart and cashier
        2. Handles credit sale logic (partial/zero payment)
        3. Creates sale record with items
        4. Updates inventory for all sold products
        5. Updates customer balance if credit sale
        6. Returns the completed sale
        
        Args:
            cart: Cart with items to sell
            cashier: User (cashier) processing the sale
            customer_name: Name of the customer (default: "Walk-in Customer")
            payment_type: Payment method (default: "Cash")
            customer_id: Optional customer ID for credit sales
            amount_paid: Optional amount paid (defaults to cart.total for full payment)
        
        Returns:
            Completed Sale instance
        
        Raises:
            ValidationError: If cart or cashier is invalid
            BusinessLogicError: If cart is empty, credit sale without customer, or sale processing fails
        """
        if cart is None:
            raise ValidationError("cart", "Cart cannot be None")
        
        if cashier is None:
            raise ValidationError("cashier", "Cashier cannot be None")
        
        if cart.is_empty():
            raise BusinessLogicError("Cannot process sale with empty cart")
        
        # Validate cart
        cart.validate()
        
        # Default amount_paid to cart total if not specified (full payment)
        if amount_paid is None:
            amount_paid = cart.total
        
        # Calculate amount_due
        amount_due = cart.total - amount_paid
        
        # Validate: if amount_due > 0, customer_id must be provided
        if amount_due > 0 and customer_id is None:
            raise BusinessLogicError("Customer ID is required for credit sales")
        
        # Validate amount_paid
        if amount_paid < 0:
            raise ValidationError("amount_paid", "Amount paid cannot be negative")
        
        if amount_paid > cart.total:
            raise ValidationError("amount_paid", "Amount paid cannot exceed total")
        
        # Calculate payment_status
        if amount_paid >= cart.total:
            payment_status = "Paid"
        elif amount_paid > Decimal("0.00"):
            payment_status = "Partial"
        else:
            payment_status = "Unpaid"
        
        # Generate bill number
        bill_number = f"BILL-{self._bill_counter:04d}"
        self._bill_counter += 1
        
        # Create sale items from cart items
        sale_items = []
        for cart_item in cart.items:
            # Get product to retrieve cost price
            product = self.product_repository.get_by_id(cart_item.product_id)
            unit_cost = product.cost_price if product and product.cost_price else Decimal("0")
            
            sale_item = SaleItem(
                product_id=cart_item.product_id,
                product_name=cart_item.product_name,
                quantity=cart_item.quantity,
                unit_price=cart_item.unit_price,
                unit_cost=unit_cost,
                line_total=cart_item.line_total
            )
            sale_items.append(sale_item)
        
        # Create sale object with credit fields
        sale = Sale(
            bill_number=bill_number,
            cashier_id=cashier.user_id,
            customer_name=customer_name,
            payment_type=payment_type,
            subtotal=cart.subtotal,
            tax_amount=cart.tax_amount,
            total=cart.total,
            items=sale_items,
            sale_date=datetime.now(),
            customer_id=customer_id,
            amount_paid=amount_paid,
            amount_due=amount_due,
            payment_status=payment_status
        )
        
        # Validate sale
        sale.validate()
        
        # Use transaction to ensure atomicity
        with self.sale_repository.db_manager.transaction():
            # Save sale to database
            sale = self.sale_repository.create(sale)
            
            # Update inventory for all items
            for item in sale.items:
                self.inventory_service.update_stock(item.product_id, -item.quantity)
            
            # If credit sale, update customer balance
            if amount_due > 0 and customer_id and self.customer_service:
                self.customer_service.customer_repository.update_balance(
                    customer_id,
                    amount_due
                )
        
        return sale
    
    def generate_bill(self, sale: Sale) -> str:
        """
        Generate a formatted bill string for a completed sale.
        
        Args:
            sale: Completed Sale instance
        
        Returns:
            Formatted bill as string
        
        Raises:
            ValidationError: If sale is invalid
        """
        if sale is None:
            raise ValidationError("sale", "Sale cannot be None")
        
        sale.validate()
        
        # Use BillFormatter if available, otherwise use simple format
        if self.bill_formatter:
            return self.bill_formatter.format_bill(sale)
        
        # Fallback to simple format
        lines = []
        lines.append("=" * 50)
        lines.append("SMART UTILITY STORE")
        lines.append("=" * 50)
        lines.append(f"Bill Number: {sale.bill_number}")
        lines.append(f"Date: {sale.sale_date.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"Cashier ID: {sale.cashier_id}")
        lines.append("=" * 50)
        lines.append("")
        
        # Build items section
        lines.append(f"{'Item':<25} {'Qty':>5} {'Price':>10} {'Total':>10}")
        lines.append("-" * 50)
        
        for item in sale.items:
            lines.append(
                f"{item.product_name:<25} "
                f"{item.quantity:>5} "
                f"${item.unit_price:>9.2f} "
                f"${item.line_total:>9.2f}"
            )
        
        lines.append("-" * 50)
        lines.append("")
        
        # Build totals section
        lines.append(f"{'Subtotal:':<40} ${sale.subtotal:>9.2f}")
        lines.append(f"{'Tax (10%):':<40} ${sale.tax_amount:>9.2f}")
        lines.append("=" * 50)
        lines.append(f"{'TOTAL:':<40} ${sale.total:>9.2f}")
        lines.append("=" * 50)
        lines.append("")
        lines.append("Thank you for your purchase!")
        lines.append("")
        
        return "\n".join(lines)
