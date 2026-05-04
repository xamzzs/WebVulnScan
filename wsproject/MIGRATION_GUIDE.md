# Django Frontend Migration Guide

## Overview
Your frontend prototype has been successfully migrated into the Django app following proper template inheritance and static file organization patterns. This guide explains all changes and how to use them.

---

## 1. Static Files Migration ✅

### File Locations

**CSS:**
- **Old Location:** `UI/css/style.css`
- **New Location:** `webscan/static/webscan/css/style.css`

**JavaScript:**
- **Old Location:** `UI/js/script.js`
- **New Location:** `webscan/static/webscan/js/script.js`

### Loading Static Files in Templates

Use Django's `{% load static %}` and `{% static %}` template tags:

```html
{% load static %}
<link rel="stylesheet" href="{% static 'webscan/css/style.css' %}">
<script src="{% static 'webscan/js/script.js' %}"></script>
```

This is already configured in [base.html](templates/webscan/base.html).

---

## 2. Template Inheritance Structure ✅

### Base Template: [base.html](templates/webscan/base.html)

The `base.html` file provides the shared layout including:
- `<head>` section with CDN links (Bootstrap, Chart.js, html2pdf)
- Sidebar navigation with Django URL links
- Topbar header
- `{% block content %}` for page-specific content

**Blocks Available for Child Templates:**
```html
{% block title %}...{% endblock %}           <!-- Page title -->
{% block topbar_title %}...{% endblock %}    <!-- Topbar heading -->
{% block content %}...{% endblock %}         <!-- Main content -->
{% block extra_css %}{% endblock %}          <!-- Page-specific CSS -->
{% block extra_js %}{% endblock %}           <!-- Page-specific JS -->
```

---

## 3. Child Templates ✅

### Dashboard: [dashboard.html](templates/webscan/dashboard.html)
- Displays system overview with stat cards
- Chart.js graph showing 7-day scan activity
- Recent scans list
- Uses context data from `DashboardService`

**Extends:** `base.html`

### New Scan: [new_scan.html](templates/webscan/new_scan.html)
- Scan configuration form
- Target URL input
- Scan module selection (checkboxes)
- Scan progress indicator (hidden until started)

**Extends:** `base.html`

### Results: [results.html](templates/webscan/results.html)
- Scan report overview banner
- Detailed findings table
- CSV/PDF export buttons
- Recommended actions section

**Extends:** `base.html`

### History: [history.html](templates/webscan/history.html)
- Complete scan history table
- Sortable columns (Scan ID, Target, Date, Status, Risk Level)
- Links to view individual scan results
- Empty state handling

**Extends:** `base.html`

### Login: [login.html](templates/webscan/login.html)
- Custom authentication form
- Integrated with Django's auth system
- Error handling and form validation
- **Does NOT extend base.html** (standalone page)

---

## 4. Django Views & Routing ✅

### Views

All views are in [webscan/views.py](webscan/views.py):

| View | URL | Template | Description |
|------|-----|----------|-------------|
| `DashboardView` | `/`, `/dashboard/` | `dashboard.html` | System overview (requires login) |
| `NewScanView` | `/scan/new/` | `new_scan.html` | Initiate scan (requires login) |
| `ResultsView` | `/scan/results/` | `results.html` | View scan findings (requires login) |
| `HistoryView` | `/scan/history/` | `history.html` | Scan history (requires login) |
| `LoginView` | `/login/` | `login.html` | User authentication |
| `LogoutView` | `/logout/` | - | User logout |

### URL Routes

All routes are configured in [webscan/urls.py](webscan/urls.py):

```python
# Authentication
/login/      → LoginView
/logout/     → LogoutView

# Main Pages (with 'webscan:' namespace)
/            → DashboardView (name: 'index')
/dashboard/  → DashboardView (name: 'dashboard')

# Scan Pages
/scan/new/     → NewScanView (name: 'new_scan')
/scan/results/ → ResultsView (name: 'results')
/scan/history/ → HistoryView (name: 'history')
```

### Using URL Names in Templates

Always use named URLs with Django's `{% url %}` tag:

```html
<!-- Good: Uses named URL -->
<a href="{% url 'webscan:dashboard' %}">Dashboard</a>

<!-- Avoid: Hardcoded paths -->
<a href="/scan/dashboard/">Dashboard</a>
```

This ensures URLs remain correct if you change the URL patterns in `urls.py`.

---

## 5. JavaScript Refactoring ✅

### What Changed

**Old SPA Router (Removed):**
```javascript
// This code is NO LONGER USED
function switchTab(tabId) { ... }
```

The SPA routing logic has been completely removed because Django now handles page routing natively.

**What Still Works:**
- Chart.js initialization (Dashboard page)
- Scan simulation/progress bar (New Scan page)
- CSV export function (Results page)
- PDF export function (Results page)

### New Script Structure

The [script.js](static/webscan/js/script.js) now:

1. **Only initializes when page loads:** Uses `DOMContentLoaded` event
2. **Conditional initialization:** Checks if page elements exist before running
3. **No routing logic:** Django handles all page navigation
4. **Clean separation:** Each feature (Chart, Scan simulation, Export) is independent

### Chart.js Initialization

**Only runs on dashboard page** (checks for `#activityChart` element):

```javascript
document.addEventListener('DOMContentLoaded', function() {
    const chartElement = document.getElementById('activityChart');
    if (chartElement) {
        // Initialize Chart.js
    }
});
```

### Scan Simulation

**Only runs on new scan page** (when "Start Scan" button is clicked):

```javascript
function startSimulation() {
    // Validate URL
    // Show progress
    // Simulate scan steps
    // Redirect to results page when complete: window.location.href = '/scan/results/';
}
```

**Note:** After scan completes, the page redirects via Django URL:
```javascript
window.location.href = '/scan/results/';
```

### Export Functions

**CSV Export (Results page):**
```javascript
function exportToCSV() { ... }
```
Triggered by `#btn-export-csv` button.

**PDF Export (Results page):**
```javascript
function exportToPDF() { ... }
```
Triggered by `#btn-export-pdf` button.

Uses [html2pdf.js](https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js) from CDN.

---

## 6. Configuration Required

### Django Settings

Add these to [settings.py](wsproject/settings.py) (already done):

```python
# Authentication URLs
LOGIN_URL = 'webscan:login'
LOGIN_REDIRECT_URL = 'webscan:dashboard'
LOGOUT_REDIRECT_URL = 'webscan:login'

# Static Files
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

### Collect Static Files

Before deploying, run:

```bash
python manage.py collectstatic --noinput
```

This copies all static files from `STATICFILES_DIRS` to `STATIC_ROOT`.

---

## 7. Running the Application

### Development Server

```bash
cd webscan/wsproject
python manage.py runserver
```

Then visit: http://127.0.0.1:8000/

### First Time Setup

1. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```

2. Create additional users:
   - Go to http://127.0.0.1:8000/admin/
   - Login with superuser credentials
   - Add new users in "Users" section

3. Login to app:
   - Visit http://127.0.0.1:8000/login/
   - Use created credentials

---

## 8. Navigation Flow

```
Entry Point
    ↓
/login/  →  LoginView  →  login.html
    ↓
(If authenticated)
    ↓
/  (Dashboard)  →  DashboardView  →  dashboard.html
    ├─→ /scan/new/      →  NewScanView    →  new_scan.html
    ├─→ /scan/results/  →  ResultsView    →  results.html
    └─→ /scan/history/  →  HistoryView    →  history.html
```

---

## 9. Custom Authentication (Optional)

To use Django's built-in authentication with custom user models:

```python
# In settings.py
AUTH_USER_MODEL = 'auth.User'  # Default, or create custom user model
```

The custom `LoginView` in [views.py](webscan/views.py) handles:
- Form rendering with bootstrap classes
- CSRF token for security
- Error messages display
- Redirect after login

---

## 10. Context Data from Views

### Dashboard Context

The `DashboardView` gets data from `DashboardService.get_dashboard_context()`:

```python
{
    'total_scans': 1248,
    'safe_targets': 1102,
    'severity_medium': 146,
    'severity_high': 24,
    'severity_critical': 89,
    'active_scans': 3,
    'chart_labels': ['Mon', 'Tue', ...],
    'chart_scans': [4, 7, 5, ...],
    'chart_issues': [2, 5, 1, ...],
    'recent_scans': [...],
}
```

Use these variables in [dashboard.html](templates/webscan/dashboard.html):
```html
{{ total_scans }}
{{ chart_labels }}
{% for scan in recent_scans %}
    {{ scan.name }}
{% endfor %}
```

---

## 11. Adding New Pages

To add a new page (e.g., "Settings"):

### 1. Create Template
```html
{# webscan/templates/webscan/settings.html #}
{% extends "webscan/base.html" %}

{% block title %}Settings - WVSS{% endblock %}
{% block topbar_title %}SETTINGS{% endblock %}

{% block content %}
    <!-- Your content here -->
{% endblock %}
```

### 2. Create View
```python
# In webscan/views.py
class SettingsView(LoginRequiredMixin, TemplateView):
    template_name = 'webscan/settings.html'
    login_url = 'webscan:login'
```

### 3. Add URL
```python
# In webscan/urls.py
path('settings/', views.SettingsView.as_view(), name='settings'),
```

### 4. Add Navigation Link
```html
{# In base.html sidebar #}
<a href="{% url 'webscan:settings' %}" class="nav-link">
    <i class="bi bi-gear"></i> Settings
</a>
```

---

## 12. File Structure Summary

```
webscan/
├── templates/webscan/
│   ├── base.html           ← Shared layout & navigation
│   ├── dashboard.html      ← Dashboard page
│   ├── new_scan.html       ← New scan form
│   ├── results.html        ← Scan results
│   ├── history.html        ← Scan history
│   └── login.html          ← Login page
├── static/webscan/
│   ├── css/
│   │   └── style.css       ← All styling (theme, layout, components)
│   └── js/
│       └── script.js       ← Refactored for Django (no SPA routing)
├── views.py                ← All page views + authentication
├── urls.py                 ← URL routing
├── models.py               ← Database models (extend as needed)
└── services/
    └── dashboard_service.py ← Business logic for dashboard
```

---

## 13. Common Tasks

### Display Dynamic Data
```html
<!-- In templates -->
{% for item in items %}
    <div>{{ item.name }}</div>
{% empty %}
    <p>No items found.</p>
{% endfor %}
```

### Handle Permissions
```python
# In views.py
from django.contrib.auth.decorators import login_required

@login_required(login_url='webscan:login')
def my_view(request):
    ...
```

### Use Template Filters
```html
{{ date_field|date:"Y-m-d" }}
{{ string|upper }}
{{ number|pluralize }}
```

### CSRF Protection
```html
<!-- In all POST forms -->
<form method="POST">
    {% csrf_token %}
    ...
</form>
```

---

## 14. Troubleshooting

### Static Files Not Loading
```bash
# Run collectstatic
python manage.py collectstatic --noinput

# Or in development, make sure DEBUG = True in settings.py
```

### Login Redirect Not Working
Check that `LOGIN_URL` in [settings.py](wsproject/settings.py) points to correct URL:
```python
LOGIN_URL = 'webscan:login'  # Must match your URL name
```

### Template Not Found
Check template path matches URL `app_name` and `template_name`:
```python
# In views.py
template_name = 'webscan/mytemplate.html'  # Must be in templates/webscan/
```

### Chart Not Showing
Verify `<canvas id="activityChart">` exists and Chart.js loaded:
```html
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
```

---

## 15. Next Steps

1. **Connect your database models** to the views to display real data
2. **Implement scan API endpoints** to handle scan creation and retrieval
3. **Add form validation** for scan parameters
4. **Implement real-time progress** using WebSockets or polling
5. **Create admin interface** for scan management (use Django admin)
6. **Add user permissions** for different user types

---

## Summary

✅ **What You Have Now:**
- Proper Django template inheritance with `base.html`
- Four separate page templates (dashboard, new_scan, results, history)
- Custom login template with authentication
- Refactored JavaScript (no SPA routing - Django handles it)
- Static files properly organized in `static/webscan/`
- Complete URL routing with named URLs
- LoginRequiredMixin for protected views
- Django settings configured for authentication

✅ **What Works:**
- Navigation between pages (Django routing)
- Chart.js on dashboard
- Scan simulation with progress bar
- CSV & PDF export from results
- User authentication & logout

🎯 **Ready to Extend With:**
- Database models for scans, targets, findings
- Real scan execution backend
- Results API endpoints
- User management system
- Advanced filtering and reporting

