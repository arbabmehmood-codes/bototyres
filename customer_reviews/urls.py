from django.urls import path
from . import views

app_name = 'customer_reviews'

urlpatterns = [
    path('', views.index, name='index'),
]

