from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('place/', views.place_order, name='place_order'),
    path('confirmation/<str:order_number>/', views.order_confirmation, name='order_confirmation'),
    path('detail/<str:order_number>/', views.order_detail, name='order_detail'),
    path('list/', views.order_list, name='order_list'),
]

