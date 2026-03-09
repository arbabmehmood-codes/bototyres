from django.urls import path
from . import views

app_name = 'dealers'

urlpatterns = [
    path('', views.index, name='index'),
    path('api/', views.api_dealers, name='api'),
]

