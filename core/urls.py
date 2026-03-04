from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('connect/', views.ConnectView.as_view(), name='connect'),
    path('alerts/', views.AlertsView.as_view(), name='alerts'),
    path('insurance/', views.InsuranceView.as_view(), name='insurance'),
]