"""Web layer tests. Run with: python manage.py test"""
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse

from analyzer.models import Analysis

SAMPLES = Path(__file__).resolve().parents[2] / "samples"


class UploadFlowTests(TestCase):
    def post(self, content):
        return self.client.post(reverse("upload"), {
            "resume": SimpleUploadedFile("cv.pdf", content, "application/pdf"),
            "job_description": (SAMPLES / "sample_job.txt").read_text(encoding="utf-8"),
        }, secure=True)

    def test_upload_shows_result_only_to_its_owner(self):
        response = self.post((SAMPLES / "sample_resume.pdf").read_bytes())
        record = Analysis.objects.get()
        url = reverse("result", args=[record.pk])
        self.assertRedirects(response, url, fetch_redirect_response=False)
        self.assertContains(self.client.get(url, secure=True), "Estimated match")
        self.assertEqual(Client().get(url, secure=True).status_code, 404)

    def test_fake_pdf_is_rejected(self):
        response = self.post(b"not a pdf")
        self.assertContains(response, "The file is not a PDF.")
        self.assertEqual(Analysis.objects.count(), 0)

    def test_owner_can_delete(self):
        self.post((SAMPLES / "sample_resume.pdf").read_bytes())
        record = Analysis.objects.get()
        self.client.post(reverse("delete", args=[record.pk]), secure=True)
        self.assertEqual(Analysis.objects.count(), 0)
