# AI-Powered Resume Analyzer & Job Matcher

Upload a PDF resume, paste a job description, and get an explainable match score,
missing skills, suggested roles and improvement tips.

## Features
- PDF upload with type, size and page checks
- Skill, education and experience extraction
- ATS-style score with a visible breakdown
- Missing skills, role suggestions and improvement tips
- Privacy: the PDF and its full text are not stored
- Accounts, password reset, report history and account deletion
- Free plan limit, pricing page, public sample report, save as PDF

## Tech stack
Python, Django, spaCy, scikit-learn, pdfplumber, MySQL (SQLite for quick start),
HTML, CSS, JavaScript.

## Quick start
Python 3.12 is recommended.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
python manage.py migrate
python manage.py test
python manage.py runserver
```

Open http://127.0.0.1:8000 and try `samples/sample_resume.pdf` with
the text in `samples/sample_job.txt`.

## Using MySQL (8.0.11 or newer)
```sql
CREATE DATABASE resume_analyzer CHARACTER SET utf8mb4;
CREATE USER 'resume_user'@'localhost' IDENTIFIED BY 'choose-a-password';
GRANT ALL PRIVILEGES ON resume_analyzer.* TO 'resume_user'@'localhost';
```
Then run `pip install -r requirements-mysql.txt`, set `DB_ENGINE=mysql` and
`DB_PASSWORD` in `.env`, and run `python manage.py migrate`.
On Linux, `mysqlclient` also needs the MySQL development headers and `pkg-config`.

## How the score works
| Part | Weight | Measured as |
|---|---|---|
| Skills | 50 | Share of the job's skills found in the resume |
| Similarity | 20 | TF-IDF cosine similarity (0.5 or more earns full marks) |
| Experience | 20 | Detected years divided by required years |
| Education | 10 | Detected degree level against the lowest level named |

If the job does not mention experience, education or any known skill, that part
is left out and the other weights are rescaled.

## Project layout
```
config/                 Django settings and URLs
analyzer/services/      parser.py, skills.py, scoring.py (no Django code)
analyzer/data/          skills.json, roles.json
analyzer/               models, forms, views, templates, static files
analyzer/tests/         logic tests and web tests
samples/                fictional resume and job description
docs/EXPLANATION.md     how each part works and why
```

## Limitations
- The score is an estimate, not what any particular ATS would produce.
- Only skills listed in `skills.json` are detected.
- "Required" and "nice to have" skills are treated the same.
- Scanned PDFs are not supported, and two-column layouts may be read out of order.
- English only. Weights are hand-chosen and not validated against hiring outcomes.

## Before deploying
Set `DEBUG=False`, a strong `SECRET_KEY` and your `ALLOWED_HOSTS`. Serve over
HTTPS with a production WSGI server, run `collectstatic` and serve the static
files, add rate limiting, and delete old results on a schedule.

## Plans
Free users get 5 checks a month. To make someone Pro, create a superuser
(`python manage.py createsuperuser`), open `/admin/` and add the user to a
group named `pro`. Online payment is not built.

## Deploying
Set these on your host: `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`,
`CSRF_TRUSTED_ORIGINS` (for example `https://yourdomain.com`), the `DB_*`
values for MySQL, and the `EMAIL_*` values. Set `BEHIND_PROXY=True` only if
your host terminates HTTPS in front of the app.

    pip install -r requirements-mysql.txt
    python manage.py collectstatic --noinput
    python manage.py migrate
    gunicorn config.wsgi

SQLite files are lost on hosts with temporary disks, so use a managed database.

## Before charging money
- Add a payment gateway and verify its webhooks on the server.
- Add rate limits on login, sign-up and uploads, and verify email addresses.
- Have the privacy policy and terms reviewed.
- Check that your chosen product name is free to use.
- Back up the database and monitor errors.
