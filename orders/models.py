from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from decimal import Decimal
import uuid

User = get_user_model()


class Order(models.Model):
    """Order model to store customer orders"""
    
    ORDER_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('cash_on_delivery', 'Cash on Delivery'),
        ('online', 'Online Payment'),
    ]
    
    # Order identification
    order_number = models.CharField(max_length=50, unique=True, editable=False)
    
    # Customer information
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    customer_name = models.CharField(max_length=255)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20)
    delivery_address = models.TextField()
    
    # Order details
    status = models.CharField(max_length=20, choices=ORDER_STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cash_on_delivery')
    payment_received = models.BooleanField(
        default=False,
        help_text="Whether payment has been received for this order"
    )
    
    # Pricing
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    fitting_total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))])
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.order_number} - {self.customer_name}"
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            # Generate unique order number
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_order_number():
        """Generate a unique order number"""
        import datetime
        # Format: ORD-YYYYMMDD-HHMMSS-XXXX (last 4 chars from UUID)
        now = datetime.datetime.now()
        date_str = now.strftime('%Y%m%d')
        time_str = now.strftime('%H%M%S')
        unique_id = str(uuid.uuid4())[:4].upper()
        return f"ORD-{date_str}-{time_str}-{unique_id}"
    
    @property
    def fitting_location_display(self):
        """Get fitting zone/location from first fitting item for display"""
        for item in self.items.filter(include_fitting=True):
            if item.fitting_zone_name:
                if item.fitting_location_other:
                    return f"{item.fitting_zone_name} – {item.fitting_location_other}"
                return item.fitting_zone_name
        return None

    def get_status_display_class(self):
        """Get CSS class for status display"""
        status_classes = {
            'pending': 'status-pending',
            'confirmed': 'status-confirmed',
            'processing': 'status-processing',
            'shipped': 'status-shipped',
            'delivered': 'status-delivered',
            'cancelled': 'status-cancelled',
        }
        return status_classes.get(self.status, 'status-pending')


class OrderItem(models.Model):
    """Individual items in an order"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    tyre = models.ForeignKey('products.Tyre', on_delete=models.SET_NULL, null=True)
    tyre_name = models.CharField(max_length=255)  # Store name in case tyre is deleted
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    include_fitting = models.BooleanField(default=False)
    fitting_zone_name = models.CharField(max_length=200, blank=True, help_text="Service zone name for fitting")
    fitting_location_other = models.CharField(max_length=500, blank=True, help_text="Custom location when 'Other' was selected")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    fitting_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))])
    item_total = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Order Item"
        verbose_name_plural = "Order Items"
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.quantity}x {self.tyre_name} - Order #{self.order.order_number}"
    
    def get_total_with_fitting(self):
        """Get total price including fitting"""
        return self.item_total + self.fitting_price
