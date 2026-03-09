from django import forms
from django.core.exceptions import ValidationError
from .models import NewsEventMedia

class NewsEventMediaForm(forms.ModelForm):
    """Form for NewsEventMedia with validation"""
    
    class Meta:
        model = NewsEventMedia
        fields = '__all__'
    
    def clean(self):
        cleaned_data = super().clean()
        media_type = cleaned_data.get('media_type')
        image = cleaned_data.get('image')
        video = cleaned_data.get('video')
        video_url = cleaned_data.get('video_url')
        
        if media_type == 'image' and not image:
            raise ValidationError({
                'image': 'Image is required when media type is Image.'
            })
        
        if media_type == 'video' and not video and not video_url:
            raise ValidationError({
                'video': 'Either video file or video URL is required when media type is Video.'
            })
        
        return cleaned_data

