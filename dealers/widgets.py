from django import forms
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe


class MapLocationWidget(forms.Widget):
    """Custom widget for selecting location on a map with search functionality"""
    
    template_name = 'dealers/admin/map_widget.html'
    
    class Media:
        css = {
            'all': (
                'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',
                'dealers/css/admin_map_widget.css',
            )
        }
        js = (
            'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',
            'dealers/js/admin_map_widget.js',
        )
    
    def __init__(self, attrs=None):
        default_attrs = {'class': 'map-location-widget'}
        if attrs:
            default_attrs.update(attrs)
        super().__init__(default_attrs)
    
    def render(self, name, value, attrs=None, renderer=None):
        context = self.get_context(name, value, attrs)
        return mark_safe(render_to_string(self.template_name, context))
    
    def get_context(self, name, value, attrs):
        context = {}
        context['widget'] = {
            'name': name,
            'value': value,
            'attrs': self.build_attrs(self.attrs, attrs),
            'template_name': self.template_name,
        }
        return context

