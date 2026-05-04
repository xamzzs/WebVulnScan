from django.db import models
from django.utils import timezone


class Target(models.Model):
    """
    Represents a target domain/URL for vulnerability scanning.
    """
    url = models.URLField(unique=True, help_text="Target URL or domain")
    domain = models.CharField(max_length=255, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Targets"

    def __str__(self):
        return self.domain


class Scan(models.Model):
    """
    Represents an individual vulnerability scan execution.
    """
    SCAN_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    target = models.ForeignKey(Target, on_delete=models.CASCADE, related_name='scans')
    scan_id = models.CharField(max_length=50, unique=True, db_index=True)
    status = models.CharField(
        max_length=20,
        choices=SCAN_STATUS_CHOICES,
        default='pending',
        db_index=True
    )
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Risk score: 0-10 scale
    risk_score = models.FloatField(null=True, blank=True, help_text="Overall risk score (0-10)")
    
    # Scan modules enabled
    enable_malware_detection = models.BooleanField(default=True)
    enable_sqli_detection = models.BooleanField(default=True)
    enable_xss_detection = models.BooleanField(default=True)
    enable_subdomain_scan = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['target', '-created_at']),
        ]

    def __str__(self):
        return f"{self.scan_id} - {self.target.domain}"

    def duration(self):
        """Return duration of scan in seconds, or None if not completed."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None

    def is_active(self):
        """Check if scan is currently running."""
        return self.status == 'running'


class Vulnerability(models.Model):
    """
    Represents a security vulnerability found during a scan.
    """
    SEVERITY_CHOICES = [
        ('critical', 'Critical'),
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
        ('info', 'Info'),
    ]

    VULN_TYPE_CHOICES = [
        ('sqli', 'SQL Injection'),
        ('xss', 'Cross-Site Scripting (XSS)'),
        ('malware', 'Malware/Blacklist'),
        ('subdomain', 'Exposed Subdomain'),
        ('open_redirect', 'Open Redirect'),
        ('csrf', 'CSRF'),
        ('header', 'Security Header Missing'),
        ('other', 'Other'),
    ]

    scan = models.ForeignKey(Scan, on_delete=models.CASCADE, related_name='vulnerabilities')
    vuln_type = models.CharField(max_length=50, choices=VULN_TYPE_CHOICES)
    severity = models.CharField(
        max_length=20,
        choices=SEVERITY_CHOICES,
        db_index=True
    )
    affected_url = models.CharField(max_length=500, help_text="Full URL or endpoint affected")
    description = models.TextField()
    recommendation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_confirmed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-severity', '-created_at']
        indexes = [
            models.Index(fields=['scan', 'severity']),
            models.Index(fields=['severity', '-created_at']),
        ]

    def __str__(self):
        return f"{self.get_vuln_type_display()} ({self.get_severity_display()}) - {self.affected_url}"
