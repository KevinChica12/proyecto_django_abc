from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('clasificar/', views.clasificar_producto, name='clasificar_producto'),
]