from django.db import models


class DataIssue(models.Model):
    class IssueType(models.TextChoices):
        MISSING = "missing", "Missing data"
        DUPLICATE = "duplicate", "Duplicate data"
        FORMAT = "format", "Incorrect format"
        MISMATCH = "mismatch", "Value mismatch"
        OTHER = "other", "Other"

    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In progress"
        FIXED = "fixed", "Fixed — ready for recheck"
        VERIFIED = "verified", "Verified"

    title = models.CharField(max_length=180)
    dataset = models.CharField(max_length=120, verbose_name="dataset / table")
    column_name = models.CharField(max_length=120, blank=True)
    issue_type = models.CharField(max_length=20, choices=IssueType.choices)
    severity = models.CharField(
        max_length=10, choices=Severity.choices, default=Severity.MEDIUM
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.OPEN
    )
    description = models.TextField()
    expected_value = models.TextField(blank=True)
    actual_value = models.TextField(blank=True)
    affected_rows = models.PositiveIntegerField(default=0)
    reporter = models.CharField(max_length=120, blank=True)
    assignee = models.CharField(max_length=120, blank=True)
    resolution = models.TextField(blank=True)
    verification_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-updated_at", "-created_at"]
        verbose_name = "data issue"
        verbose_name_plural = "data issues"

    def __str__(self):
        return self.title


class StatusHistory(models.Model):
    issue = models.ForeignKey(
        DataIssue, on_delete=models.CASCADE, related_name="status_history"
    )
    from_status = models.CharField(max_length=20, choices=DataIssue.Status.choices)
    to_status = models.CharField(max_length=20, choices=DataIssue.Status.choices)
    note = models.TextField(blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]
        verbose_name_plural = "status history"

    def __str__(self):
        return f"{self.issue}: {self.get_from_status_display()} → {self.get_to_status_display()}"
