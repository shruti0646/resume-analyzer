from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from . import plans
from .forms import SignUpForm, UploadForm
from .models import Analysis, Usage
from .services.parser import ResumeError, extract_text
from .services.scoring import analyze


def home(request):
    return render(request, "analyzer/home.html", {"limit": plans.FREE_MONTHLY_LIMIT})


def pricing(request):
    return render(request, "analyzer/pricing.html", {"limit": plans.FREE_MONTHLY_LIMIT})


def privacy(request):
    return render(request, "analyzer/privacy.html")


def terms(request):
    return render(request, "analyzer/terms.html")


def sample(request):
    """A report built from the fictional sample files, visible without an account."""
    with open(settings.BASE_DIR / "samples" / "sample_resume.pdf", "rb") as handle:
        text = extract_text(handle)
    job = (settings.BASE_DIR / "samples" / "sample_job.txt").read_text(encoding="utf-8")
    return render(request, "analyzer/result.html",
                  {"data": analyze(text, job), "title": "Sample report"})


@require_http_methods(["GET", "POST"])
def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("dashboard")
    return render(request, "analyzer/signup.html", {"form": form})


@login_required
def dashboard(request):
    reports = Analysis.objects.filter(user=request.user)
    return render(request, "analyzer/dashboard.html", {
        "reports": reports,
        "remaining": plans.remaining(request.user),
    })


@login_required
@require_http_methods(["GET", "POST"])
def upload(request):
    left = plans.remaining(request.user)
    if left == 0:
        return redirect("pricing")
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        try:
            text = extract_text(form.cleaned_data["resume"])
        except ResumeError as error:
            form.add_error("resume", str(error))
        else:
            data = analyze(text, form.cleaned_data["job_description"])
            # Only the results are stored, never the PDF or its full text.
            record = Analysis.objects.create(
                user=request.user, job_title=form.cleaned_data["job_title"],
                score=data["score"], result=data)
            Usage.objects.create(user=request.user)
            return redirect("result", pk=record.pk)
    return render(request, "analyzer/upload.html", {"form": form, "remaining": left})


@login_required
def result(request, pk):
    record = get_object_or_404(Analysis, pk=pk, user=request.user)
    return render(request, "analyzer/result.html", {
        "record": record, "data": record.result,
        "title": record.job_title or "Match report",
    })


@login_required
@require_POST
def delete(request, pk):
    get_object_or_404(Analysis, pk=pk, user=request.user).delete()
    return redirect("dashboard")


@login_required
@require_POST
def delete_account(request):
    user = request.user
    logout(request)
    user.delete()
    return redirect("home")
