from django import forms

from .models import DataIssue


class DataIssueForm(forms.ModelForm):
    class Meta:
        model = DataIssue
        fields = [
            "title",
            "dataset",
            "column_name",
            "issue_type",
            "severity",
            "description",
            "expected_value",
            "actual_value",
            "affected_rows",
            "reporter",
            "assignee",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "expected_value": forms.Textarea(attrs={"rows": 2}),
            "actual_value": forms.Textarea(attrs={"rows": 2}),
        }


class StatusUpdateForm(forms.Form):
    status = forms.ChoiceField(label="Naya status")
    resolution = forms.CharField(
        label="Fix ka summary",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    verification_notes = forms.CharField(
        label="Recheck ke notes",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    TRANSITIONS = {
        DataIssue.Status.OPEN: [DataIssue.Status.IN_PROGRESS],
        DataIssue.Status.IN_PROGRESS: [DataIssue.Status.FIXED],
        DataIssue.Status.FIXED: [
            DataIssue.Status.VERIFIED,
            DataIssue.Status.IN_PROGRESS,
        ],
        DataIssue.Status.VERIFIED: [DataIssue.Status.IN_PROGRESS],
    }

    def __init__(self, *args, issue, **kwargs):
        self.issue = issue
        super().__init__(*args, **kwargs)
        next_statuses = self.TRANSITIONS[issue.status]
        self.fields["status"].choices = [
            (status, DataIssue.Status(status).label) for status in next_statuses
        ]

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("status") == DataIssue.Status.FIXED and not cleaned_data.get(
            "resolution"
        ):
            self.add_error("resolution", "Fix karne ka summary zaroor likhein.")
        if cleaned_data.get("status") == DataIssue.Status.VERIFIED and not cleaned_data.get(
            "verification_notes"
        ):
            self.add_error("verification_notes", "Recheck ka result zaroor likhein.")
        return cleaned_data
