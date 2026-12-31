# How it works, and why

## The flow
1. `forms.py` checks the file and job description.
2. `services/parser.py` turns the PDF into text and sections.
3. `services/skills.py` finds skills.
4. `services/scoring.py` scores, recommends and suggests.
5. `views.py` saves the result and shows it.

## Choices

| Choice | Why | Why not the alternative |
|---|---|---|
| Django | Forms, CSRF protection, ORM, migrations and admin are built in | Flask and FastAPI are good, but you would assemble these pieces yourself. FastAPI suits an API-first app better |
| MySQL | In your stack, widely used, has a JSON column type | PostgreSQL would work just as well. MongoDB adds little for one simple table |
| SQLite by default | A reviewer can run the project with no database server | It is weaker with many simultaneous writes, so use MySQL when deployed |
| pdfplumber | MIT licence, good layout-aware text extraction | pypdf is lighter but often gets spacing wrong. PyMuPDF is fast but is AGPL or commercial. OCR is needed only for scans |
| spaCy PhraseMatcher | Matches whole tokens, so "Java" is not found in "JavaScript"; fast | A trained NER model needs many labelled resumes. An LLM costs money per request, varies between runs and sends personal data to a third party |
| `spacy.blank("en")` | Only the tokenizer is needed, so no model download | `en_core_web_sm` has no skill label, so it would not help here |
| Skill list in JSON | Easy to read, edit and test | Skills not on the list are missed. A public taxonomy such as ESCO is a possible next step |
| Regex for degrees and dates | Predictable and testable | It misses unusual formats. A model would need training data |
| TF-IDF | Small, fast and explainable | Sentence embeddings understand meaning better but add a large dependency. With only two documents IDF does little, so read this as word overlap |
| Weighted score | Every point can be explained | A learned model needs real hiring data, and can copy its biases |
| Rule-based suggestions | Never invent experience | Generated text is richer but can make things up |
| Server-rendered templates | One app to run and deploy | React is useful for rich interfaces; this has two pages |
| Processing during the request | A short PDF is small enough for this | Celery and Redis are worth adding for OCR, batches or slow models |

## Each part

**parser.py**
- `extract_text` limits pages and turns library errors into readable messages.
- `split_sections` looks for known headings, so job dates are not mixed up with degree dates.
- `experience_years` converts dates to month numbers and merges overlaps, so two
  jobs held at once are not counted twice. Year-only ranges are approximate.

**skills.py**
- Each skill has one canonical name and several aliases.
- "C", "R", "Go" and "Excel" are also ordinary letters or words, so they are
  matched only in lists or the Skills section.
- Some skills imply others: MySQL counts as SQL.
- If spaCy is missing, a regex fallback is used so the logic can still be tested.

**scoring.py**
- Keyword overlap carries the most weight because it is the clearest signal.
- Parts the job does not ask for are removed rather than given free marks.
- Role suggestions compare your skills with small profiles in `roles.json`.

**forms.py and views.py**
- The first bytes are checked because a file name can be faked.
- Uploads stay in memory and only results are saved.
- Result IDs are random UUIDs, and the session is checked before showing or deleting one.
- A visitor who loses the session cannot reopen a result. Add user accounts for history.

**models.py**
- One table. The result is JSON because it is always read as a whole. If you later
  want reports such as "most common missing skill", move skills into their own tables.

## Interview questions to prepare
- *Where is the AI?* NLP token matching and TF-IDF similarity. Say plainly that the
  score is rule-based and no model was trained.
- *How accurate is it?* It has not been measured yet. Label 20 to 30 resumes by hand
  and report precision and recall for skills. This is the best next step.
- *What would you improve?* Embeddings, required versus optional skills, OCR, accounts.
