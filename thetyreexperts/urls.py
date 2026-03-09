"""
URL configuration for thetyreexperts project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.staticfiles.urls import staticfiles_urlpatterns

urlpatterns = [
    path('admin/', include('admin_panel.urls')),  # Custom admin panel
    # path('django-admin/', admin.site.urls),  # Django default admin - DISABLED (use custom admin panel instead)
    path('', include('home.urls')),
    path('about/', include('about.urls')),
    path('our-history/', include('history.urls')),
    path('news-events/', include('news_events.urls')),
    path('customer-reviews/', include('customer_reviews.urls')),
    path('products/', include('products.urls')),
    path('contact/', include('contactus.urls')),
    path('dealers-location/', include('dealers.urls')),
    path('services/', include('services.urls')),
    path('careers/', include('careers.urls')),
    path('users/', include('users.urls')),
    path('cart/', include('cart.urls')),
    path('orders/', include('orders.urls')),
    path('profile/', include('user_profile.urls')),
]

# Serve static and media files during development
# IMPORTANT: These patterns are ONLY active when DEBUG=True
# In production, your web server (nginx/apache) should serve static and media files
# DO NOT rely on Django to serve static files in production - it's inefficient and insecure
if settings.DEBUG:
    # Use staticfiles_urlpatterns for better static file serving in development
    # This automatically finds static files from all apps and STATICFILES_DIRS
    urlpatterns += staticfiles_urlpatterns()
    # Serve media files during development
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
