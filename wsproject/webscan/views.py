from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from webscan.services.dashboard_service import DashboardService


class LoginView(LoginView):
    """
    Custom login view.
    
    Uses the custom login.html template and redirects to dashboard on success.
    """
    template_name = 'webscan/login.html'
    redirect_authenticated_user = True
    next_page = reverse_lazy('webscan:dashboard')


class LogoutView(LogoutView):
    """
    Custom logout view.
    
    Logs out the user and redirects to the login page.
    """
    next_page = reverse_lazy('webscan:login')


class DashboardView(LoginRequiredMixin, TemplateView):
    """
    Dashboard view - displays vulnerability scanning system overview.
    
    Fetches all dashboard data from DashboardService and passes it to template.
    Uses LoginRequiredMixin to require authentication.
    """
    template_name = 'webscan/dashboard.html'
    login_url = 'webscan:login'
    
    def get_context_data(self, **kwargs):
        """Build context with dashboard data from service layer."""
        context = super().get_context_data(**kwargs)
        # Get all dashboard data from service
        dashboard_data = DashboardService.get_dashboard_context()
        context.update(dashboard_data)
        return context


class NewScanView(LoginRequiredMixin, TemplateView):
    """
    New Scan page view.
    
    Displays the form for initiating a new vulnerability scan.
    Uses LoginRequiredMixin to require authentication.
    """
    template_name = 'webscan/new_scan.html'
    login_url = 'webscan:login'


class ResultsView(LoginRequiredMixin, TemplateView):
    """
    Scan Results page view.
    
    Displays the detailed findings from a completed scan.
    Uses LoginRequiredMixin to require authentication.
    """
    template_name = 'webscan/results.html'
    login_url = 'webscan:login'
    
    def get_context_data(self, **kwargs):
        """Build context with scan results data."""
        context = super().get_context_data(**kwargs)
        # You can fetch specific scan results here based on query parameters
        # For now, we'll use placeholder data
        return context


class HistoryView(LoginRequiredMixin, TemplateView):
    """
    Scan History page view.
    
    Displays a list of all previous scans.
    Uses LoginRequiredMixin to require authentication.
    """
    template_name = 'webscan/history.html'
    login_url = 'webscan:login'
    
    def get_context_data(self, **kwargs):
        """Build context with scan history data."""
        context = super().get_context_data(**kwargs)
        # Fetch scan history from service or models
        # For now, we'll use placeholder data
        context['scans'] = []
        return context

