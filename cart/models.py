from django.db import models
from django.contrib.auth.models import User
from products.models import Tyre, ServiceZone
from decimal import Decimal


class Cart(models.Model):
    """Shopping cart for a user"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Cart"
        verbose_name_plural = "Carts"
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Cart for {self.user.username}"
    
    def get_total_items(self):
        """Get total number of items in cart"""
        return self.items.aggregate(total=models.Sum('quantity'))['total'] or 0
    
    def get_total_price(self):
        """Calculate total price of all items in cart"""
        total = Decimal('0.00')
        for item in self.items.all():
            total += item.get_total_price()
        return total
    
    def get_fitting_fee(self):
        """Fixed fitting charge - applied once per order when any item has fitting"""
        for item in self.items.filter(include_fitting=True):
            if item.fitting_zone:
                return item.fitting_zone.fixed_price
            return item.tyre.fitting_price  # fallback to tyre default
        return Decimal('0.00')

    def get_total_price_with_fitting(self):
        """Calculate total price including fitting (fixed fee once per order)"""
        return self.get_total_price() + self.get_fitting_fee()


class CartItem(models.Model):
    """Individual item in a cart"""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    tyre = models.ForeignKey(Tyre, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    include_fitting = models.BooleanField(default=False)
    fitting_zone = models.ForeignKey(ServiceZone, on_delete=models.SET_NULL, null=True, blank=True, related_name='cart_items')
    fitting_location_other = models.CharField(max_length=500, blank=True, help_text="Custom location when 'Other' is selected")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Cart Item"
        verbose_name_plural = "Cart Items"
        unique_together = ['cart', 'tyre', 'include_fitting']
        ordering = ['-created_at']
    
    def __str__(self):
        fitting_text = "with fitting" if self.include_fitting else "without fitting"
        return f"{self.quantity}x {self.tyre.name} ({fitting_text})"
    
    def get_unit_price(self):
        """Get price per unit based on quantity"""
        return self.tyre.get_price_for_quantity(self.quantity) / self.quantity
    
    def get_total_price(self):
        """Get total price for this item (without fitting)"""
        return Decimal(str(self.tyre.get_price_for_quantity(self.quantity)))
    
    def get_fitting_price(self):
        """Fitting is charged once at cart level - per-item fitting is 0 for display"""
        return Decimal('0.00')

    def get_total_price_with_fitting(self):
        """Item total (fitting charged once at cart level)"""
        return self.get_total_price()
