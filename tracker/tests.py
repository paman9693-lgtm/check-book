from django.test import TestCase
from django.urls import reverse

from .models import DataIssue, StatusHistory


class DataIssueWorkflowTests(TestCase):
    def setUp(self):
        self.issue = DataIssue.objects.create(
            title="Missing customer email",
            dataset="customers",
            column_name="email",
            issue_type=DataIssue.IssueType.MISSING,
            severity=DataIssue.Severity.HIGH,
            description="Some active customer rows have no email address.",
            affected_rows=12,
        )

    def test_dashboard_and_search_show_reported_issue(self):
        dashboard = self.client.get(reverse("dashboard"))
        results = self.client.get(reverse("issue_list"), {"q": "customers"})

        self.assertContains(dashboard, "Missing customer email")
        self.assertContains(results, "Missing customer email")
        self.assertEqual(results.context["issues"].count(), 1)

    def test_issue_can_be_fixed_then_verified_with_recheck_notes(self):
        self.client.post(
            reverse("issue_update_status", args=[self.issue.pk]),
            {"status": DataIssue.Status.IN_PROGRESS},
        )
        fixed_response = self.client.post(
            reverse("issue_update_status", args=[self.issue.pk]),
            {
                "status": DataIssue.Status.FIXED,
                "resolution": "Backfilled emails from the verified source.",
            },
        )
        self.assertEqual(fixed_response.status_code, 302)
        self.issue.refresh_from_db()
        self.assertEqual(self.issue.status, DataIssue.Status.FIXED)

        self.client.post(
            reverse("issue_update_status", args=[self.issue.pk]),
            {
                "status": DataIssue.Status.VERIFIED,
                "verification_notes": "All 12 rows now have valid emails.",
            },
        )
        self.issue.refresh_from_db()
        self.assertEqual(self.issue.status, DataIssue.Status.VERIFIED)
        self.assertIsNotNone(self.issue.verified_at)
        self.assertEqual(self.issue.status_history.count(), 3)
        self.assertEqual(
            self.issue.status_history.first().to_status, DataIssue.Status.VERIFIED
        )

    def test_cannot_skip_status_steps_or_verify_without_notes(self):
        response = self.client.post(
            reverse("issue_update_status", args=[self.issue.pk]),
            {
                "status": DataIssue.Status.VERIFIED,
                "verification_notes": "Looks good.",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.issue.refresh_from_db()
        self.assertEqual(self.issue.status, DataIssue.Status.OPEN)
        self.assertFalse(StatusHistory.objects.exists())

        self.client.post(
            reverse("issue_update_status", args=[self.issue.pk]),
            {"status": DataIssue.Status.IN_PROGRESS},
        )
        self.client.post(
            reverse("issue_update_status", args=[self.issue.pk]),
            {"status": DataIssue.Status.FIXED},
        )
        self.issue.refresh_from_db()
        self.assertEqual(self.issue.status, DataIssue.Status.IN_PROGRESS)

    def test_create_issue_requires_core_problem_details(self):
        response = self.client.post(
            reverse("issue_create"),
            {
                "title": "Bad date format",
                "dataset": "orders",
                "issue_type": DataIssue.IssueType.FORMAT,
                "severity": DataIssue.Severity.MEDIUM,
                "description": "Order date is not ISO formatted.",
                "affected_rows": 3,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(DataIssue.objects.filter(title="Bad date format").exists())
