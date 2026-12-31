from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

MAX_UPLOAD_BYTES = 2 * 1024 * 1024


class SignUpForm(UserCreationForm):
    email = forms.EmailField(help_text="Used to reset your password.")

    class Meta:
        model = User
        fields = ["username", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class UploadForm(forms.Form):
    job_title = forms.CharField(label="Job title (optional)", max_length=100, required=False)
    resume = forms.FileField(
        label="Resume (PDF, up to 2 MB)",
        # Very large requests are dropped before validation and arrive as "missing".
        error_messages={"required": "Choose a PDF of up to 2 MB."},
        widget=forms.ClearableFileInput(attrs={"accept": "application/pdf"}),
    )
    job_description = forms.CharField(
        label="Job description",
        min_length=50,
        max_length=10000,
        widget=forms.Textarea(attrs={"rows": 10, "placeholder": "Paste the full job post here"}),
    )

    def clean_resume(self):
        upload = self.cleaned_data["resume"]
        if upload.size > MAX_UPLOAD_BYTES:
            raise forms.ValidationError("The file is larger than 2 MB.")
        # Check the file's first bytes: the name and content type can be faked.
        header = upload.read(5)
        upload.seek(0)
        if header != b"%PDF-":
            raise forms.ValidationError("The file is not a PDF.")
        return upload
