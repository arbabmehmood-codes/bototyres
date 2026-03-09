from django.db import models

# Create your models here.

class NotificationBanner(models.Model):
    """Model for managing notification banner at the top of the home page"""
    
    BACKGROUND_COLOR_CHOICES = [
        ('bg-red', 'Red'),
        ('bg-blue', 'Blue'),
        ('bg-green', 'Green'),
        ('bg-orange', 'Orange'),
        ('bg-purple', 'Purple'),
        ('bg-black', 'Black'),
    ]
    
    message = models.CharField(
        max_length=500,
        help_text="The notification message to display in the banner"
    )
    background_color = models.CharField(
        max_length=20,
        choices=BACKGROUND_COLOR_CHOICES,
        default='bg-red',
        blank=True,
        help_text="Predefined background color for the notification banner (leave blank if using custom color code)"
    )
    custom_color_code = models.CharField(
        max_length=7,
        blank=True,
        help_text="Custom color code (e.g., #FF5733 or #dc3545). If provided, this will override the background color option above."
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this notification banner is currently active"
    )
    scroll_speed = models.IntegerField(
        default=60,
        help_text="Scroll speed for the notification text (1-100, lower is faster)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Notification Banner"
        verbose_name_plural = "Notification Banners"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.message[:50]}... ({'Active' if self.is_active else 'Inactive'})"


class MainSlider(models.Model):
    """Main slider container - there should be only one instance"""
    
    title = models.CharField(
        max_length=200,
        default="Main Slider",
        help_text="Title for the main slider"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether the main slider is currently active"
    )
    slider_interval = models.PositiveIntegerField(
        default=5000,
        help_text="Slider interval in milliseconds (default: 5000ms)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Main Slider"
        verbose_name_plural = "Main Slider"
    
    def __str__(self):
        return self.title


class SliderImage(models.Model):
    """Individual images for the main slider"""
    
    slider = models.ForeignKey(
        MainSlider,
        on_delete=models.CASCADE,
        related_name='images',
        help_text="The main slider this image belongs to"
    )
    image = models.ImageField(
        upload_to='hero_slider/',
        help_text="Upload slider image (recommended size: 1920x1080px)"
    )
    title = models.CharField(
        max_length=200,
        blank=True,
        help_text="Optional title for this image (for admin reference)"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Order in which the image appears (lower numbers appear first)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this image is currently active"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Slider Image"
        verbose_name_plural = "Slider Images"
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return f"{self.title or 'Untitled Image'} (Order: {self.order})"


class HotSalesProduct(models.Model):
    """Model for hot sales products displayed on the home page"""
    
    tyre = models.ForeignKey(
        'products.Tyre',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='hot_sales_products',
        help_text="Link to actual tyre product (optional - if not linked, will use custom name/price)"
    )
    name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Product name (auto-filled from tyre if linked, or enter custom name)"
    )
    image = models.ImageField(
        upload_to='hot_sales/',
        blank=True,
        null=True,
        help_text="Product image (auto-filled from tyre if linked, or upload custom image)"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Product price (auto-filled from tyre if linked, or enter custom price)"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this product is currently displayed"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Hot Sales Product"
        verbose_name_plural = "Hot Sales Products"
        ordering = ['order', '-created_at']
    
    def get_name(self):
        """Get product name from tyre or custom name"""
        if self.tyre:
            return self.tyre.name
        return self.name or "Product"
    
    def get_image(self):
        """Get product image from tyre or custom image"""
        if self.tyre and self.tyre.main_image:
            return self.tyre.main_image
        return self.image
    
    def get_price(self):
        """Get product price from tyre or custom price"""
        if self.tyre:
            return self.tyre.get_current_price()
        return self.price or 0
    
    def get_url(self):
        """Get product detail URL"""
        if self.tyre:
            return self.tyre.get_absolute_url()
        return None
    
    def __str__(self):
        return f"{self.get_name()} - Rs {self.get_price()}"


class TyrePattern(models.Model):
    """Model for tyre pattern images displayed on the home page"""
    
    name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Optional name/title for this pattern (for admin reference)"
    )
    image = models.ImageField(
        upload_to='tyre_patterns/',
        help_text="Tyre pattern image (recommended size: 400x400px or similar square format)"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this pattern is currently displayed"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Tyre Pattern"
        verbose_name_plural = "Tyre Patterns"
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return f"{self.name or 'Tyre Pattern'} (Order: {self.order})"


class ServiceVanImage(models.Model):
    """Model for service van images displayed on the home page"""
    
    name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Optional name/title for this image (for admin reference)"
    )
    image = models.ImageField(
        upload_to='service_van/',
        help_text="Service van image (recommended size: 800x600px or similar landscape format)"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this image is currently displayed"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Service Van Image"
        verbose_name_plural = "Service Van Images"
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return f"{self.name or 'Service Van Image'} (Order: {self.order})"


class CustomerReviewImage(models.Model):
    """Model for customer review images displayed on the home page"""
    
    IMAGE_TYPE_CHOICES = [
        ('regular', 'Regular (706x456)'),
        ('tall', 'Tall (706x1157)'),
    ]
    
    name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Optional name/title for this review image (for admin reference)"
    )
    image = models.ImageField(
        upload_to='customer_reviews/',
        help_text="Review image - Regular: 706x456px, Tall: 706x1157px"
    )
    image_type = models.CharField(
        max_length=10,
        choices=IMAGE_TYPE_CHOICES,
        default='regular',
        help_text="Image type: Regular (706x456) or Tall (706x1157)"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this review image is currently displayed"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Customer Review Image"
        verbose_name_plural = "Customer Review Images"
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return f"{self.name or 'Review Image'} ({self.get_image_type_display()}) - Order: {self.order}"