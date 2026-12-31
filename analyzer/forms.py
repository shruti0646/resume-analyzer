from django import forms

MAX_UPLOAD_BYTES = 2 * 1024 * 1024


class UploadForm(forms.Form):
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
        widget=forms.Textarea(attrs={"rows": 10}),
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
