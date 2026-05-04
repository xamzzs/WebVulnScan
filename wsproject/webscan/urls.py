from django.urls import path
from webscan import views

app_name = 'webscan'

urlpatterns = [
    # Authentication URLs
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    
    # Dashboard & Main Pages
    path('', views.DashboardView.as_view(), name='index'),
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    
    # Scan Pages
    path('scan/new/', views.NewScanView.as_view(), name='new_scan'),
    path('scan/results/', views.ResultsView.as_view(), name='results'),
    path('scan/history/', views.HistoryView.as_view(), name='history'),
]
