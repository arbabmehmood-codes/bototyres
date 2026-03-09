from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Inline admin for order items"""
    model = OrderItem
    readonly_fields = ('tyre_name', 'quantity', 'include_fitting', 'unit_price', 'fitting_price', 'item_total', 'created_at')
    can_delete = False
    extra = 0
    
    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin interface for Order model"""
    list_display = ('order_number', 'customer_name', 'customer_email', 'status', 'payment_method', 'total_amount', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('order_number', 'customer_name', 'customer_email', 'customer_phone')
    readonly_fields = ('order_number', 'created_at', 'updated_at')
    inlines = [OrderItemInline]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'status', 'payment_method', 'user')
        }),
        ('Customer Information', {
            'fields': ('customer_name', 'customer_email', 'customer_phone', 'delivery_address')
        }),
        ('Order Summary', {
            'fields': ('subtotal', 'fitting_total', 'total_amount')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """Make order items read-only after creation"""
        if obj:  # Editing an existing order
            return self.readonly_fields + ('subtotal', 'fitting_total', 'total_amount', 'customer_name', 'customer_email', 'customer_phone', 'delivery_address')
        return self.readonly_fields
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of orders"""
        return False


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Admin interface for OrderItem model"""
    list_display = ('order', 'tyre_name', 'quantity', 'include_fitting', 'item_total', 'created_at')
    list_filter = ('include_fitting', 'created_at')
    search_fields = ('order__order_number', 'tyre_name')
    readonly_fields = ('order', 'tyre', 'tyre_name', 'quantity', 'include_fitting', 'unit_price', 'fitting_price', 'item_total', 'created_at')
    
    def has_add_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
