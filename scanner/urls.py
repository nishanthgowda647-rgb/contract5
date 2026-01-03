from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add/', views.add_competitor, name='add_competitor'),
    path('scan/<int:competitor_id>/', views.trigger_scan, name='trigger_scan'),
    path('compare/', views.compare_competitors, name='compare_competitors'),
]