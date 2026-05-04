"""
Dashboard service layer.
Handles all business logic for dashboard data aggregation and statistics.
"""
import json
from django.db.models import Count, Q, F
from django.utils import timezone
from datetime import timedelta
from webscan.models import Scan, Vulnerability, Target


class DashboardService:
    """
    Service class for retrieving and calculating dashboard statistics.
    Keeps view logic thin and testable.
    """

    @staticmethod
    def get_total_scans():
        """Get count of all scans."""
        return Scan.objects.count()

    @staticmethod
    def get_active_scans():
        """Get count of currently running scans."""
        return Scan.objects.filter(status='running').count()

    @staticmethod
    def get_completed_scans():
        """Get count of completed scans."""
        return Scan.objects.filter(status='completed').count()

    @staticmethod
    def get_failed_scans():
        """Get count of failed scans."""
        return Scan.objects.filter(status='failed').count()

    @staticmethod
    def get_total_vulnerabilities():
        """Get count of all discovered vulnerabilities."""
        return Vulnerability.objects.count()

    @staticmethod
    def get_vulnerabilities_by_severity():
        """
        Get breakdown of vulnerabilities by severity level.
        
        Returns:
            dict: {
                'critical': count,
                'high': count,
                'medium': count,
                'low': count,
                'info': count,
            }
        """
        severities = ['critical', 'high', 'medium', 'low', 'info']
        severity_counts = {}

        for severity in severities:
            count = Vulnerability.objects.filter(severity=severity).count()
            severity_counts[severity] = count

        return severity_counts

    @staticmethod
    def get_safe_targets():
        """
        Get count of targets with no critical or high vulnerabilities.
        """
        targets_with_issues = Target.objects.filter(
            scans__vulnerabilities__severity__in=['critical', 'high']
        ).distinct().count()
        
        total_targets = Target.objects.count()
        return max(0, total_targets - targets_with_issues)

    @staticmethod
    def get_recent_scans(limit=5):
        """
        Get recent completed scans with basic vulnerability summary.
        
        Args:
            limit: Number of scans to return
            
        Returns:
            QuerySet of recent scans ordered by date
        """
        scans = Scan.objects.filter(
            status__in=['completed', 'failed']
        ).select_related('target').prefetch_related(
            'vulnerabilities'
        ).order_by('-completed_at')[:limit]
        
        # Annotate each scan with vulnerability counts
        result = []
        for scan in scans:
            vulns = scan.vulnerabilities.all()
            result.append({
                'scan': scan,
                'vulns_count': vulns.count(),
                'critical_count': vulns.filter(severity='critical').count(),
                'high_count': vulns.filter(severity='high').count(),
            })
        
        return result

    @staticmethod
    def get_scan_activity_chart_data(days=7):
        """
        Get scan activity data for chart visualization over the last N days.
        
        Args:
            days: Number of days to retrieve data for
            
        Returns:
            dict: {
                'labels': ['Mon', 'Tue', ...],
                'scans_performed': [4, 7, 5, ...],
                'issues_found': [2, 5, 1, ...],
            }
        """
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days - 1)
        
        labels = []
        scans_performed = []
        issues_found = []
        
        # Generate data for each day
        for i in range(days):
            current_date = start_date + timedelta(days=i)
            labels.append(current_date.strftime('%a'))  # Mon, Tue, etc.
            
            # Count scans completed on this day
            day_scans = Scan.objects.filter(
                completed_at__date=current_date,
                status__in=['completed', 'failed']
            ).count()
            scans_performed.append(day_scans)
            
            # Count vulnerabilities found in scans on this day
            day_vulns = Vulnerability.objects.filter(
                created_at__date=current_date
            ).count()
            issues_found.append(day_vulns)
        
        return {
            'labels': labels,
            'scans_performed': scans_performed,
            'issues_found': issues_found,
        }

    @staticmethod
    def get_dashboard_context():
        """
        Aggregate all dashboard data into a single context dict.
        Used by the view to pass all data to the template.
        """
        severity_data = DashboardService.get_vulnerabilities_by_severity()
        chart_data = DashboardService.get_scan_activity_chart_data(days=7)
        recent_scans = DashboardService.get_recent_scans(limit=5)

        return {
            'total_scans': DashboardService.get_total_scans(),
            'active_scans': DashboardService.get_active_scans(),
            'completed_scans': DashboardService.get_completed_scans(),
            'failed_scans': DashboardService.get_failed_scans(),
            'total_vulnerabilities': DashboardService.get_total_vulnerabilities(),
            'safe_targets': DashboardService.get_safe_targets(),
            'severity_critical': severity_data.get('critical', 0),
            'severity_high': severity_data.get('high', 0),
            'severity_medium': severity_data.get('medium', 0),
            'severity_low': severity_data.get('low', 0),
            'severity_info': severity_data.get('info', 0),
            # Convert chart data to JSON strings for safe template rendering
            'chart_labels': json.dumps(chart_data['labels']),
            'chart_scans': json.dumps(chart_data['scans_performed']),
            'chart_issues': json.dumps(chart_data['issues_found']),
            'recent_scans': recent_scans,
        }
