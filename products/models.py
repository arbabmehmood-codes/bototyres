from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from decimal import Decimal


class TyreCategory(models.Model):
    """Categories like Passenger, SUV, Van, etc."""
    name = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Tyre Category"
        verbose_name_plural = "Tyre Categories"
    
    def __str__(self):
        return self.name


class Brand(models.Model):
    """Tyre brand names (BOTO, Michelin, etc.)"""
    name = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Brand"
        verbose_name_plural = "Brands"
    
    def __str__(self):
        return self.name


class Tyre(models.Model):
    """
    Main tyre product model
    
    Every tyre has 4 core essential properties:
    1. Width - First part before the slash (e.g., 205 in 205/60R16)
    2. Profile - Number after the slash (e.g., 60 in 205/60R16)
    3. Rim Size - After the "R" (e.g., 16 in 205/60R16)
    4. Price - Current price of the tyre
    """
    
    # Basic Information
    brand = models.ForeignKey('Brand', on_delete=models.SET_NULL, null=True, related_name='tyres', help_text="Select brand name")
    name = models.CharField(max_length=200, blank=True, editable=False, help_text="Auto-generated from brand, width, profile, and rim size")
    slug = models.SlugField(unique=True, blank=True, help_text="URL-friendly identifier (auto-generated if left blank)")
    sku = models.CharField(max_length=100, unique=True, blank=True, help_text="Stock Keeping Unit (auto-generated if left blank)")
    
    # Description
    short_description = models.TextField(max_length=300, blank=True)
    full_description = models.TextField(blank=True)
    
    # Core Properties - The 4 Essential Attributes
    # 1. Width - First part before the slash (e.g., 205 in 205/60R16, or A, B, C, D for special sizes)
    width = models.CharField(max_length=20, help_text="Tyre width in mm or letter code - First part before the slash (e.g., 205 in 205/60R16, or A, B, C, D for special sizes)")
    # 2. Profile - Number after the slash (e.g., 60 in 205/60R16)
    aspect_ratio = models.CharField(max_length=20, help_text="Aspect ratio/Profile - Number or letter after the slash (e.g., 60 in 205/60R16, or A, B, C, D for special sizes)")
    # 3. Rim Size - After the "R" (e.g., 16 in 205/60R16)
    rim_diameter = models.CharField(max_length=20, help_text="Rim diameter in inches or letter code - After the 'R' (e.g., 16 in 205/60R16, or A, B, C, D for special sizes)")
    # Category and Use fields REMOVED
    
    # Tyre Type Features
    is_run_flat = models.BooleanField(default=False, help_text="Run-flat tyre technology")
    is_eco = models.BooleanField(default=False, help_text="Eco-friendly tyre")
    is_sport = models.BooleanField(default=False, help_text="Sport/Performance tyre")
    
    # EU Label Ratings (optional)
    fuel_efficiency = models.CharField(max_length=1, blank=True, null=True, choices=[
        ('A', 'A - Best'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
        ('E', 'E'),
        ('F', 'F'),
        ('G', 'G - Worst'),
    ], help_text="EU fuel efficiency rating")
    wet_grip = models.CharField(max_length=1, blank=True, null=True, choices=[
        ('A', 'A - Best'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
        ('E', 'E'),
        ('F', 'F'),
        ('G', 'G - Worst'),
    ], help_text="EU wet grip rating")
    noise_db = models.PositiveIntegerField(null=True, blank=True, help_text="Noise level in decibels")
    
    # 4. Price - Core Property
    list_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))], help_text="Base price for 1 tyre - One of the 4 core properties")
    
    # Optional Custom Prices for Quantity Discounts (leave blank to use base price × quantity)
    price_2_tyres = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))], help_text="Custom price for 2 tyres (optional - leave blank to use base price × 2)")
    price_3_tyres = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))], help_text="Custom price for 3 tyres (optional - leave blank to use base price × 3)")
    price_4_tyres = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))], help_text="Custom price for 4 tyres (optional - leave blank to use base price × 4)")
    price_5_plus_tyres_per_tyre = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))], help_text="Custom price per tyre for 5+ tyres (optional - leave blank to use base price)")
    
    # Sale Price (for single tyre)
    sale_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))], help_text="Sale price for 1 tyre (used when is_on_sale is enabled)")
    
    # Optional Sale Prices for Quantity Discounts (used when is_on_sale is enabled)
    sale_price_2_tyres = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))], help_text="Sale price for 2 tyres (optional - leave blank to use sale price × 2)")
    sale_price_3_tyres = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))], help_text="Sale price for 3 tyres (optional - leave blank to use sale price × 3)")
    sale_price_4_tyres = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))], help_text="Sale price for 4 tyres (optional - leave blank to use sale price × 4)")
    sale_price_5_plus_tyres_per_tyre = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal('0.01'))], help_text="Sale price per tyre for 5+ tyres (optional - leave blank to use sale price)")
    fitting_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('15.00'), help_text="Additional price for fitting")
    
    # Stock and Availability
    stock_quantity = models.PositiveIntegerField(default=0)
    is_in_stock = models.BooleanField(default=True)
    low_stock_threshold = models.PositiveIntegerField(default=10)
    
    # Marketing
    is_featured = models.BooleanField(default=False)
    is_bestseller = models.BooleanField(default=False)
    is_on_sale = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    # Ratings
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('5.00'))])
    review_count = models.PositiveIntegerField(default=0)
    
    # Images
    main_image = models.ImageField(upload_to='tyres/', help_text="Main product image")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Tyre"
        verbose_name_plural = "Tyres"
        indexes = [
            models.Index(fields=['is_active', 'is_featured']),
        ]
    
    def save(self, *args, **kwargs):
        """Auto-generate name, slug, and SKU from brand, width, profile, and rim size"""
        from django.utils.text import slugify
        
        brand_name = self.brand.name if self.brand else 'BOTO'
        brand_code = brand_name.upper()[:4] if brand_name else 'BOTO'
        
        # Auto-generate name if it's a new object or if core properties have changed
        if self._state.adding:
            # New object - always generate name
            self.name = f"{brand_name} {self.width}/{self.aspect_ratio}R{self.rim_diameter}"
        else:
            # Existing object - check if core properties changed
            try:
                old_obj = Tyre.objects.get(pk=self.pk)
                old_brand_name = old_obj.brand.name if old_obj.brand else 'BOTO'
                if (old_brand_name != brand_name or 
                    old_obj.width != self.width or 
                    old_obj.aspect_ratio != self.aspect_ratio or 
                    old_obj.rim_diameter != self.rim_diameter):
                    self.name = f"{brand_name} {self.width}/{self.aspect_ratio}R{self.rim_diameter}"
            except Tyre.DoesNotExist:
                self.name = f"{brand_name} {self.width}/{self.aspect_ratio}R{self.rim_diameter}"
        
        # Auto-generate slug if not provided or if it's a new object
        if not self.slug or (self._state.adding and not self.slug):
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            
            # Ensure slug is unique
            while Tyre.objects.filter(slug=slug).exclude(pk=self.pk if not self._state.adding else None).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            
            self.slug = slug
        
        # Auto-generate SKU if not provided or if it's a new object
        if not self.sku or (self._state.adding and not self.sku):
            base_sku = f"{brand_code}-{self.width}-{self.aspect_ratio}-R{self.rim_diameter}"
            sku = base_sku
            counter = 1
            
            # Ensure SKU is unique
            while Tyre.objects.filter(sku=sku).exclude(pk=self.pk if not self._state.adding else None).exists():
                sku = f"{base_sku}-{counter}"
                counter += 1
            
            self.sku = sku
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name if self.name else f"{self.brand.name if self.brand else 'BOTO'} {self.width}/{self.aspect_ratio}R{self.rim_diameter}"
    
    def get_size_display(self):
        """Returns tyre size in standard format: 205/55 R16"""
        return f"{self.width}/{self.aspect_ratio} R{self.rim_diameter}"
    
    def get_core_size_display(self):
        """Returns core tyre size format: 205/60R16 (Width/ProfileRim)"""
        return f"{self.width}/{self.aspect_ratio}R{self.rim_diameter}"
    
    # Core Properties - The 4 essential attributes
    @property
    def core_width(self):
        """Width - First part before the slash (e.g., 205)"""
        return self.width
    
    @property
    def core_profile(self):
        """Profile - Number after the slash (e.g., 60)"""
        return self.aspect_ratio
    
    @property
    def core_rim_size(self):
        """Rim Size - After the 'R' (e.g., 16)"""
        return self.rim_diameter
    
    @property
    def core_price(self):
        """Price - Current price of the tyre"""
        return self.get_current_price()
    
    @property
    def brand_name(self):
        """Returns brand name or 'BOTO' as default"""
        return self.brand.name if self.brand else 'BOTO'
    
    def get_current_price(self):
        """Returns the current price (sale price if on sale, otherwise list price)"""
        if self.is_on_sale and self.sale_price:
            return self.sale_price
        return self.list_price
    
    def get_discount_percentage(self):
        """Calculate discount percentage if on sale"""
        if self.is_on_sale and self.sale_price and self.list_price > self.sale_price:
            return int(((self.list_price - self.sale_price) / self.list_price) * 100)
        return 0
    
    def get_save_amount(self):
        """Calculate save amount if on sale"""
        if self.is_on_sale and self.sale_price and self.list_price > self.sale_price:
            return self.list_price - self.sale_price
        return Decimal('0.00')
    
    def get_stock_status(self):
        """Returns stock status string"""
        if not self.is_in_stock or self.stock_quantity == 0:
            return "Out of Stock"
        else:
            return "In Stock"
    
    def get_fitted_price(self):
        """Returns the price including fitting"""
        return self.get_current_price() + self.fitting_price
    
    def get_rating_stars(self):
        """Returns list of 5 integers representing star rating (1 = filled, 0 = empty)"""
        rating = int(round(self.average_rating))
        return [1 if i < rating else 0 for i in range(5)]
    
    def get_absolute_url(self):
        """Returns the URL to the product detail page"""
        if not self.slug:
            # Return a safe fallback URL if slug is empty
            return reverse('products:index')
        return reverse('products:detail', kwargs={'slug': self.slug})
    
    def get_price_for_quantity(self, quantity):
        """Get total price for a specific quantity (uses sale prices if on sale, otherwise regular prices)"""
        # Determine base price (sale_price if on sale, otherwise list_price)
        base_price = float(self.sale_price) if (self.is_on_sale and self.sale_price) else float(self.list_price)
        
        if quantity == 1:
            return base_price
        elif quantity == 2:
            # Use sale price if on sale and set, otherwise use regular price, otherwise base × 2
            if self.is_on_sale and self.sale_price_2_tyres:
                return float(self.sale_price_2_tyres)
            elif self.price_2_tyres:
                return float(self.price_2_tyres)
            else:
                return base_price * 2
        elif quantity == 3:
            # Use sale price if on sale and set, otherwise use regular price, otherwise base × 3
            if self.is_on_sale and self.sale_price_3_tyres:
                return float(self.sale_price_3_tyres)
            elif self.price_3_tyres:
                return float(self.price_3_tyres)
            else:
                return base_price * 3
        elif quantity == 4:
            # Use sale price if on sale and set, otherwise use regular price, otherwise base × 4
            if self.is_on_sale and self.sale_price_4_tyres:
                return float(self.sale_price_4_tyres)
            elif self.price_4_tyres:
                return float(self.price_4_tyres)
            else:
                return base_price * 4
        elif quantity >= 5:
            # For 5+, use sale price per tyre if on sale and set, otherwise regular price per tyre, otherwise base price
            if self.is_on_sale and self.sale_price_5_plus_tyres_per_tyre:
                price_per_tyre = float(self.sale_price_5_plus_tyres_per_tyre)
            elif self.price_5_plus_tyres_per_tyre:
                price_per_tyre = float(self.price_5_plus_tyres_per_tyre)
            else:
                price_per_tyre = base_price
            return price_per_tyre * quantity
        else:
            return base_price * quantity
    
    def get_quantity_prices(self):
        """Get prices for quantities 1-5 as a dictionary (total prices)"""
        return {
            1: self.get_price_for_quantity(1),
            2: self.get_price_for_quantity(2),
            3: self.get_price_for_quantity(3),
            4: self.get_price_for_quantity(4),
            5: self.get_price_for_quantity(5),
        }


class TyreImage(models.Model):
    """Additional images for a tyre"""
    tyre = models.ForeignKey(Tyre, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='tyres/images/')
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Tyre Image"
        verbose_name_plural = "Tyre Images"
    
    def __str__(self):
        return f"{self.tyre.name} - Image {self.order}"


class TyreReview(models.Model):
    """Customer reviews for tyres"""
    tyre = models.ForeignKey(Tyre, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100, help_text="Reviewer name")
    email = models.EmailField(blank=True)
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(max_length=200)
    review_text = models.TextField()
    is_verified_purchase = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False, help_text="Review must be approved before display")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Tyre Review"
        verbose_name_plural = "Tyre Reviews"
    
    def __str__(self):
        return f"{self.name} - {self.tyre.name} ({self.rating}/5)"


class BulkPricing(models.Model):
    """Bulk pricing tiers for tyres (1, 2, 3, 4, 5+ tyres)"""
    tyre = models.ForeignKey(Tyre, on_delete=models.CASCADE, related_name='bulk_pricing')
    min_quantity = models.PositiveIntegerField(help_text="Minimum quantity for this tier")
    max_quantity = models.PositiveIntegerField(null=True, blank=True, help_text="Maximum quantity (null = unlimited)")
    price_per_tyre = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['min_quantity']
        verbose_name = "Bulk Pricing"
        verbose_name_plural = "Bulk Pricing Tiers"
        unique_together = [['tyre', 'min_quantity']]
    
    def __str__(self):
        if self.max_quantity:
            return f"{self.tyre.name} - {self.min_quantity}-{self.max_quantity} tyres: Rs {self.price_per_tyre}"
        return f"{self.tyre.name} - {self.min_quantity}+ tyres: Rs {self.price_per_tyre}"


class ServiceZone(models.Model):
    """Service zones for onsite fitting - manageable from admin with custom pricing"""
    name = models.CharField(max_length=200, help_text="Zone name (e.g. DHA & Cantonment Zone)")
    slug = models.SlugField(max_length=100, unique=True, help_text="URL-friendly identifier")
    fixed_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('500.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Fixed fitting charge for this zone (PKR) - applied once per order regardless of tyre count"
    )
    order = models.PositiveIntegerField(default=0, help_text="Display order (lower = first)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = "Service Zone"
        verbose_name_plural = "Service Zones"

    def __str__(self):
        return f"{self.name} - ₨{self.fixed_price} (fixed)"

