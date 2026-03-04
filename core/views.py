from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib import messages
from .models import FarmerCorner, Alert

class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['farmer_corners'] = FarmerCorner.objects.filter(is_active=True)
        return context

class AboutView(TemplateView):
    template_name = 'core/about.html'

class ConnectView(TemplateView):
    template_name = 'core/connect.html'

class AlertsView(TemplateView):
    template_name = 'core/alerts.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['alerts'] = Alert.objects.filter(is_active=True)[:10]
        return context

class InsuranceView(TemplateView):
    template_name = 'core/insurance.html'   