from django.urls import path
from . import views

app_name = 'careers'

urlpatterns = [
    path('', views.index, name='index'),
    path('<int:job_id>/', views.job_detail, name='job_detail'),
]

