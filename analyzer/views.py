from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .forms import UploadForm
from .models import Analysis
from .services.parser import ResumeError, extract_text
from .services.scoring import analyze

SESSION_KEY = "analyses"


@require_http_methods(["GET", "POST"])
def upload(request):
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        try:
            text = extract_text(form.cleaned_data["resume"])
        except ResumeError as error:
            form.add_error("resume", str(error))
        else:
            data = analyze(text, form.cleaned_data["job_description"])
            # Only the results are stored, never the PDF or its full text.
            record = Analysis.objects.create(score=data["score"], result=data)
            request.session[SESSION_KEY] = [*request.session.get(SESSION_KEY, []), str(record.pk)]
            return redirect("result", pk=record.pk)
    return render(request, "analyzer/upload.html", {"form": form})


def _owned(request, pk):
    """Only the browser session that created a result may see or delete it."""
    if str(pk) not in request.session.get(SESSION_KEY, []):
        raise Http404
    return get_object_or_404(Analysis, pk=pk)


def result(request, pk):
    record = _owned(request, pk)
    return render(request, "analyzer/result.html", {"record": record, "data": record.result})


@require_POST
def delete(request, pk):
    _owned(request, pk).delete()
    return redirect("upload")
