from django.urls import path
from . import views

app_name = 'news_events'

urlpatterns = [
    path('', views.index, name='index'),
]

