from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import DataIssueForm, StatusUpdateForm
from .models import DataIssue, StatusHistory


def dashboard(request):
    issues = DataIssue.objects.all()
    status_counts = {
        row["status"]: row["total"]
        for row in issues.values("status").annotate(total=Count("id"))
    }
    context = {
        "total_issues": issues.count(),
        "open_count": status_counts.get(DataIssue.Status.OPEN, 0),
        "in_progress_count": status_counts.get(DataIssue.Status.IN_PROGRESS, 0),
        "recheck_count": status_counts.get(DataIssue.Status.FIXED, 0),
        "verified_count": status_counts.get(DataIssue.Status.VERIFIED, 0),
        "critical_count": issues.filter(severity=DataIssue.Severity.CRITICAL)
        .exclude(status=DataIssue.Status.VERIFIED)
        .count(),
        "recent_issues": issues[:6],
    }
    return render(request, "tracker/dashboard.html", context)


def issue_list(request):
    issues = DataIssue.objects.all()
    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    severity = request.GET.get("severity", "")

    if search:
        issues = issues.filter(
            Q(title__icontains=search)
            | Q(dataset__icontains=search)
            | Q(column_name__icontains=search)
            | Q(description__icontains=search)
            | Q(assignee__icontains=search)
        )
    if status in DataIssue.Status.values:
        issues = issues.filter(status=status)
    if severity in DataIssue.Severity.values:
        issues = issues.filter(severity=severity)

    return render(
        request,
        "tracker/issue_list.html",
        {
            "issues": issues,
            "search": search,
            "selected_status": status,
            "selected_severity": severity,
            "statuses": DataIssue.Status.choices,
            "severities": DataIssue.Severity.choices,
        },
    )


def issue_detail(request, pk):
    issue = get_object_or_404(DataIssue, pk=pk)
    return render(
        request,
        "tracker/issue_detail.html",
        {
            "issue": issue,
            "status_form": StatusUpdateForm(issue=issue),
        },
    )


def issue_create(request):
    if request.method == "POST":
        form = DataIssueForm(request.POST)
        if form.is_valid():
            issue = form.save()
            messages.success(request, "Data issue report ho gaya.")
            return redirect("issue_detail", pk=issue.pk)
    else:
        form = DataIssueForm()
    return render(
        request,
        "tracker/issue_form.html",
        {"form": form, "page_title": "Naya data issue report karein"},
    )


def issue_edit(request, pk):
    issue = get_object_or_404(DataIssue, pk=pk)
    if request.method == "POST":
        form = DataIssueForm(request.POST, instance=issue)
        if form.is_valid():
            form.save()
            messages.success(request, "Issue details update ho gaye.")
            return redirect("issue_detail", pk=issue.pk)
    else:
        form = DataIssueForm(instance=issue)
    return render(
        request,
        "tracker/issue_form.html",
        {"form": form, "page_title": "Issue details edit karein", "issue": issue},
    )


def issue_delete(request, pk):
    issue = get_object_or_404(DataIssue, pk=pk)
    if request.method == "POST":
        issue.delete()
        messages.success(request, "Issue delete kar diya gaya.")
        return redirect("issue_list")
    return render(request, "tracker/issue_confirm_delete.html", {"issue": issue})


@require_POST
def issue_update_status(request, pk):
    issue = get_object_or_404(DataIssue, pk=pk)
    form = StatusUpdateForm(request.POST, issue=issue)
    if form.is_valid():
        old_status = issue.status
        new_status = form.cleaned_data["status"]
        issue.status = new_status
        if form.cleaned_data["resolution"]:
            issue.resolution = form.cleaned_data["resolution"]
        if form.cleaned_data["verification_notes"]:
            issue.verification_notes = form.cleaned_data["verification_notes"]
        issue.verified_at = (
            timezone.now() if new_status == DataIssue.Status.VERIFIED else None
        )
        issue.save()
        note = (
            form.cleaned_data["verification_notes"]
            if new_status == DataIssue.Status.VERIFIED
            else form.cleaned_data["resolution"]
        )
        StatusHistory.objects.create(
            issue=issue,
            from_status=old_status,
            to_status=new_status,
            note=note,
        )
        messages.success(request, f"Status {issue.get_status_display()} kar diya gaya.")
    else:
        messages.error(request, "Status update nahi hua. Required notes check karein.")
    return redirect("issue_detail", pk=issue.pk)
