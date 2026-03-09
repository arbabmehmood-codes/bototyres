from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.cart_view, name='view'),
    path('sidebar/', views.cart_sidebar, name='sidebar'),
    path('add/<int:tyre_id>/', views.add_to_cart, name='add'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove'),
    path('remove-session/<str:item_key>/', views.remove_from_cart, name='remove_session'),
    path('update/<int:item_id>/', views.update_cart_item, name='update'),
    path('update-session/<str:item_key>/', views.update_cart_item, name='update_session'),
    path('toggle-fitting/<int:item_id>/', views.toggle_fitting, name='toggle_fitting'),
    path('toggle-fitting-session/<str:item_key>/', views.toggle_fitting, name='toggle_fitting_session'),
    path('count/', views.get_cart_count, name='count'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/confirm/', views.checkout_confirm, name='checkout_confirm'),
]

