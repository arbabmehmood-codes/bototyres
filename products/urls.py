from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.index, name='index'),
    path('filter-options/', views.filter_options, name='filter_options'),
    path('tyre-bulk-pricing/<int:tyre_id>/', views.tyre_bulk_pricing, name='tyre_bulk_pricing'),
    path('<slug:slug>/', views.detail, name='detail'),
]

