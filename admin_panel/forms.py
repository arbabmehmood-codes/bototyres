from django import forms
from products.models import Tyre, Brand, TyreCategory, ServiceZone
from orders.models import Order
from home.models import NotificationBanner, MainSlider, SliderImage, HotSalesProduct, TyrePattern, ServiceVanImage, CustomerReviewImage
from dealers.models import DealerLocation
from customer_reviews.models import Review, ReviewMedia
from news_events.models import NewsEvent, NewsEventMedia
from django.forms import inlineformset_factory
from about.models import CEOVision, TeamMember, WelfareAssociation
from services.models import Service, ServiceImage
from careers.models import Job, JobApplication, CVSubmission
from history.models import HistoryMilestone
from contactus.models import ContactInfo
from base.models import FooterInfo
from users.models import GoogleOAuthSettings


# Google OAuth Settings Form
class GoogleOAuthSettingsForm(forms.ModelForm):
    class Meta:
        model = GoogleOAuthSettings
        fields = ['client_id', 'client_secret', 'is_active']
        widgets = {
            'client_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'xxxxx.apps.googleusercontent.com',
            }),
            'client_secret': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'GOCSPX-xxxxxxxxxxxx (leave blank to keep existing)',
                'autocomplete': 'new-password',
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        help_texts = {
            'client_id': 'From Google Cloud Console → APIs & Services → Credentials',
            'client_secret': 'Leave blank when editing to keep existing secret',
            'is_active': 'Enable Gmail/Google sign-in on login and signup pages',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['client_secret'].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)
        # If client_secret is blank when editing, keep the existing one
        if not self.cleaned_data.get('client_secret') and instance.pk:
            instance.client_secret = GoogleOAuthSettings.objects.get(pk=instance.pk).client_secret
        if commit:
            instance.save()
        return instance


# Footer Info Form
class FooterInfoForm(forms.ModelForm):
    class Meta:
        model = FooterInfo
        fields = [
            'about_title', 'about_text',
            'facebook_url', 'tiktok_url', 'instagram_url',
            'email', 'phone', 'phone_link', 'address',
            'copyright_text', 'whatsapp_number'
        ]
        widgets = {
            'about_title': forms.TextInput(attrs={'class': 'form-control'}),
            'about_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'facebook_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://facebook.com/...'}),
            'tiktok_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://tiktok.com/...'}),
            'instagram_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://instagram.com/...'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Display format: +92-336-4242406'}),
            'phone_link': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'For tel: link: 03364242406'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'copyright_text': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Year is added automatically'}),
            'whatsapp_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '923364242406 (no +)'}),
        }


# Contact Info Form
class ContactInfoForm(forms.ModelForm):
    class Meta:
        model = ContactInfo
        fields = ['address', 'phone', 'email', 'hours_weekdays', 'hours_saturday', 'hours_sunday', 'map_embed_url']
        widgets = {
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'hours_weekdays': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 9:00 AM - 6:00 PM'}),
            'hours_saturday': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 10:00 AM - 4:00 PM'}),
            'hours_sunday': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Closed'}),
            'map_embed_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Google Maps embed URL (optional)'}),
        }


# Products Forms
class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ['name', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TyreCategoryForm(forms.ModelForm):
    class Meta:
        model = TyreCategory
        fields = ['name', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TyreForm(forms.ModelForm):
    class Meta:
        model = Tyre
        fields = [
            'brand', 'width', 'aspect_ratio', 'rim_diameter', 'list_price',
            'short_description', 'full_description', 'main_image',
            'is_run_flat', 'is_eco', 'is_sport',
            'fuel_efficiency', 'wet_grip', 'noise_db',
            'sale_price', 'is_on_sale',
            'price_2_tyres', 'price_3_tyres', 'price_4_tyres', 'price_5_plus_tyres_per_tyre',
            'sale_price_2_tyres', 'sale_price_3_tyres', 'sale_price_4_tyres', 'sale_price_5_plus_tyres_per_tyre',
            'fitting_price', 'stock_quantity', 'is_in_stock', 'low_stock_threshold',
            'is_featured', 'is_bestseller', 'is_active'
        ]
        widgets = {
            'brand': forms.Select(attrs={'class': 'form-control'}),
            'width': forms.TextInput(attrs={'class': 'form-control'}),
            'aspect_ratio': forms.TextInput(attrs={'class': 'form-control'}),
            'rim_diameter': forms.TextInput(attrs={'class': 'form-control'}),
            'list_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'short_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'full_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'main_image': forms.FileInput(attrs={'class': 'form-control'}),
            'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'price_2_tyres': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'price_3_tyres': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'price_4_tyres': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'price_5_plus_tyres_per_tyre': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'sale_price_2_tyres': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'sale_price_3_tyres': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'sale_price_4_tyres': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'sale_price_5_plus_tyres_per_tyre': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'fitting_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'low_stock_threshold': forms.NumberInput(attrs={'class': 'form-control'}),
            'fuel_efficiency': forms.Select(attrs={'class': 'form-control'}),
            'wet_grip': forms.Select(attrs={'class': 'form-control'}),
            'noise_db': forms.NumberInput(attrs={'class': 'form-control'}),
        }


# Home Forms
class NotificationBannerForm(forms.ModelForm):
    class Meta:
        model = NotificationBanner
        fields = ['message', 'background_color', 'custom_color_code', 'is_active', 'scroll_speed']
        widgets = {
            'message': forms.TextInput(attrs={'class': 'form-control'}),
            'background_color': forms.Select(attrs={'class': 'form-control'}),
            'custom_color_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '#FF5733'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'scroll_speed': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class MainSliderForm(forms.ModelForm):
    class Meta:
        model = MainSlider
        fields = ['title', 'is_active', 'slider_interval']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'slider_interval': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class SliderImageForm(forms.ModelForm):
    class Meta:
        model = SliderImage
        fields = ['slider', 'image', 'title', 'order', 'is_active']
        widgets = {
            'slider': forms.Select(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class HotSalesProductForm(forms.ModelForm):
    class Meta:
        model = HotSalesProduct
        fields = ['tyre', 'name', 'image', 'price', 'order', 'is_active']
        widgets = {
            'tyre': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ServiceVanImageForm(forms.ModelForm):
    class Meta:
        model = ServiceVanImage
        fields = ['name', 'image', 'order', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TyrePatternForm(forms.ModelForm):
    class Meta:
        model = TyrePattern
        fields = ['name', 'image', 'order', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ServiceZoneForm(forms.ModelForm):
    class Meta:
        model = ServiceZone
        fields = ['name', 'slug', 'fixed_price', 'order', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. DHA & Cantonment Zone'}),
            'slug': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. dha_cantonment'}),
            'fixed_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CustomerReviewImageForm(forms.ModelForm):
    class Meta:
        model = CustomerReviewImage
        fields = ['name', 'image', 'image_type', 'order', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'image_type': forms.Select(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


# Dealers Forms
class DealerLocationForm(forms.ModelForm):
    class Meta:
        model = DealerLocation
        fields = '__all__'  # Use all fields from model
        widgets = {
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'readonly': True}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'readonly': True}),
        }


# Reviews Forms
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['customer_name', 'title', 'description', 'order', 'is_active']
        widgets = {
            'customer_name': forms.TextInput(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ReviewMediaForm(forms.ModelForm):
    """Form for adding images/videos to reviews"""
    class Meta:
        model = ReviewMedia
        fields = ['media_type', 'image', 'video', 'video_url', 'text', 'order', 'is_active']
        widgets = {
            'media_type': forms.Select(attrs={'class': 'form-control media-type-select'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'video': forms.FileInput(attrs={'class': 'form-control'}),
            'video_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'YouTube, Vimeo URL...'}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Caption or description'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        from django.core.exceptions import ValidationError
        cleaned_data = super().clean()
        if not any(cleaned_data.get(f) for f in ['media_type', 'image', 'video', 'video_url', 'text']):
            return cleaned_data
        media_type = cleaned_data.get('media_type', 'image')
        image = cleaned_data.get('image')
        video = cleaned_data.get('video')
        video_url = cleaned_data.get('video_url')
        if media_type == 'image' and not image and not (self.instance and self.instance.pk and self.instance.image):
            raise ValidationError({'image': 'Image is required when media type is Image.'})
        if media_type == 'video' and not video and not video_url and not (self.instance and self.instance.pk and (self.instance.video or self.instance.video_url)):
            raise ValidationError({'video': 'Either video file or video URL is required when media type is Video.'})
        return cleaned_data


ReviewMediaFormSet = inlineformset_factory(
    Review,
    ReviewMedia,
    form=ReviewMediaForm,
    extra=2,
    can_delete=True,
    min_num=0,
    validate_min=False,
)


# News Events Forms
class NewsEventForm(forms.ModelForm):
    class Meta:
        model = NewsEvent
        fields = ['title', 'description', 'event_date', 'location', 'order', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class NewsEventMediaForm(forms.ModelForm):
    """Form for adding images/videos to news/events"""
    class Meta:
        model = NewsEventMedia
        fields = ['media_type', 'image', 'video', 'video_url', 'text', 'order', 'is_active']
        widgets = {
            'media_type': forms.Select(attrs={'class': 'form-control media-type-select'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'video': forms.FileInput(attrs={'class': 'form-control'}),
            'video_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'YouTube, Vimeo URL...'}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Caption or description'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        from django.core.exceptions import ValidationError
        cleaned_data = super().clean()
        # Skip validation for empty forms (formset extras)
        if not any(cleaned_data.get(f) for f in ['media_type', 'image', 'video', 'video_url', 'text']):
            return cleaned_data
        media_type = cleaned_data.get('media_type', 'image')
        image = cleaned_data.get('image')
        video = cleaned_data.get('video')
        video_url = cleaned_data.get('video_url')
        if media_type == 'image' and not image and not (self.instance and self.instance.pk and self.instance.image):
            raise ValidationError({'image': 'Image is required when media type is Image.'})
        if media_type == 'video' and not video and not video_url and not (self.instance and self.instance.pk and (self.instance.video or self.instance.video_url)):
            raise ValidationError({'video': 'Either video file or video URL is required when media type is Video.'})
        return cleaned_data


NewsEventMediaFormSet = inlineformset_factory(
    NewsEvent,
    NewsEventMedia,
    form=NewsEventMediaForm,
    extra=2,
    can_delete=True,
    min_num=0,
    validate_min=False,
)


# About Forms
class CEOVisionForm(forms.ModelForm):
    class Meta:
        model = CEOVision
        fields = ['title', 'description', 'image', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TeamMemberForm(forms.ModelForm):
    class Meta:
        model = TeamMember
        fields = ['name', 'position', 'image', 'order', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'position': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class WelfareAssociationForm(forms.ModelForm):
    class Meta:
        model = WelfareAssociation
        fields = ['name', 'image', 'order', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


# Services Forms
class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['title', 'description', 'short_description', 'order', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'short_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ServiceImageForm(forms.ModelForm):
    """Form for adding images to services"""
    class Meta:
        model = ServiceImage
        fields = ['image', 'alt_text', 'order', 'is_active']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'alt_text': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Alternative text for accessibility'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


ServiceImageFormSet = inlineformset_factory(
    Service,
    ServiceImage,
    form=ServiceImageForm,
    extra=2,
    can_delete=True,
    min_num=0,
    validate_min=False,
)


# Careers Forms
class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'description', 'requirements', 'location', 'department', 'job_type', 'salary_range', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'job_type': forms.Select(attrs={'class': 'form-control'}),
            'salary_range': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


# History Forms
class HistoryMilestoneForm(forms.ModelForm):
    class Meta:
        model = HistoryMilestone
        fields = ['year', 'title', 'description', 'image', 'order', 'is_active', 'is_special']
        widgets = {
            'year': forms.TextInput(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_special': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

