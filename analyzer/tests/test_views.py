"""Web layer tests. Run with: python manage.py test"""
from pathlib import Path

from django.contrib.auth.models import Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from analyzer import plans
from analyzer.models import Analysis, Usage

SAMPLES = Path(__file__).resolve().parents[2] / "samples"


class WebTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("asha", "asha@example.com", "a-long-test-password")
        self.client.force_login(self.user)

    def post(self, content):
        return self.client.post(reverse("upload"), {
            "resume": SimpleUploadedFile("cv.pdf", content, "application/pdf"),
            "job_description": (SAMPLES / "sample_job.txt").read_text(encoding="utf-8"),
        }, secure=True)

    def good_post(self):
        return self.post((SAMPLES / "sample_resume.pdf").read_bytes())

    def test_public_pages_load(self):
        self.client.logout()
        for name in ["home", "pricing", "privacy", "terms", "sample", "signup", "login",
                     "password_reset"]:
            self.assertEqual(self.client.get(reverse(name), secure=True).status_code, 200, name)

    def test_analysis_needs_login(self):
        self.client.logout()
        response = self.client.get(reverse("upload"), secure=True)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_report_is_private(self):
        self.good_post()
        url = reverse("result", args=[Analysis.objects.get().pk])
        self.assertContains(self.client.get(url, secure=True), "Estimated match")
        self.client.force_login(User.objects.create_user("other"))
        self.assertEqual(self.client.get(url, secure=True).status_code, 404)

    def test_fake_pdf_does_not_use_a_credit(self):
        self.assertContains(self.post(b"not a pdf"), "The file is not a PDF.")
        self.assertEqual(Usage.objects.count(), 0)

    def test_free_limit_survives_deleting_reports(self):
        for _ in range(plans.FREE_MONTHLY_LIMIT):
            self.good_post()
        Analysis.objects.all().delete()
        self.assertRedirects(self.good_post(), reverse("pricing"), fetch_redirect_response=False)

    def test_pro_is_unlimited(self):
        self.user.groups.add(Group.objects.create(name="pro"))
        self.assertIsNone(plans.remaining(self.user))

    def test_delete_account_removes_reports(self):
        self.good_post()
        self.client.post(reverse("delete_account"), secure=True)
        self.assertEqual(Analysis.objects.count(), 0)
        self.assertEqual(User.objects.count(), 0)
