# AI Resume Analyzer

Compare a PDF or DOCX resume with a job posting, inspect the evidence
behind a match score, and plan what to learn next.

**Status** — The core workflow runs locally with React, Flask and MySQL.
Public deployment is pending. No live demo URL is available yet.

![Dashboard showing synthetic comparisons](docs/screenshots/dashboard.png)

## Problem and approach

Job postings mix hard requirements with preferences and broad descriptions.
A student may want to know which requirements are visible in a resume,
which terms need clarification and what to practice. This application
separates exact skill coverage from text similarity, shows related tools
separately and links the gaps to suggested projects.

- Register, sign in, edit your name or password and sign out.
- Upload a document, review extracted information and compare the same
  resume against several jobs.
- Inspect required, preferred, missing and related skills, keywords and
  the score calculation.
- Review historical scores, filter by job or score, delete reports or
  remove a resume and all associated comparisons.

## Architecture

```mermaid
flowchart LR
  U[Browser] --> R[React 19 / Router / Recharts]
  R -->|Axios JSON or multipart| F[Flask blueprints]
  F --> A[JWT cookies and owner checks]
  A --> P[PyMuPDF and python-docx]
  P --> S[Skill dictionary and job rules]
  S --> M[scikit-learn TF-IDF and cosine]
  M --> L[Learning suggestions]
  A --> D[SQLAlchemy]
  L --> D
  D --> DB[(MySQL 8)]
```

The UI uses Vite 8, Lucide and CSS. Flask-Migrate versions the relational
schema. The [database guide and ER diagram](database/README.md) explain
the seven application tables. [Generated MySQL DDL](database/schema.sql)
and [API contracts](docs/api.md) are included.

## How scoring works

The parser normalizes whitespace. The skill engine uses boundaries and
case-normalized aliases to recognize names such as JS, JavaScript, C# and
C++. A rule-based parser separates explicitly required and preferred
phrases. Enter extra skill fields when the posting is ambiguous.

1. Count distinct matched required skills and divide by the number of
   recognized required skills. Multiply by 100.
2. Normalize aliases and fit a TF-IDF vectorizer on the two documents.
   Compute cosine similarity and multiply by 100.
3. Combine 70% skill coverage with 30% text similarity. If coverage is
   unavailable, display it as unavailable and use text similarity alone.
   Empty or unusable text produces a validation error.

For three matches out of four, coverage is 75%. With 20% text similarity,
the example result is 0.7 × 75 + 0.3 × 20 = 58.5%. Related skills receive
no exact credit. Text similarity can still reflect terms in preferred
requirements. The score is a heuristic for comparing documents. It cannot
predict an interview, hiring decision or employer screening score.

![Example of score components from synthetic documents](docs/screenshots/results.png)

## Windows setup

Tested locally with Python 3.13.7, Node 24.19.0 and MySQL 8.0.43.
Run the following PowerShell commands from the repository root in a
fresh checkout. Skip creation steps for an existing configured workspace.

```powershell
Set-Location backend
if (!(Test-Path .venv)) { python -m venv .venv }
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install --dry-run --only-binary=:all: -r requirements.txt
& $py -m pip install --only-binary=:all: -r requirements.txt
& $py -m pip check
if (!(Test-Path .env)) { & $py setup_env.py }
```

Choose one database setup.

- Existing MySQL service on 3306 — use `& $py provision.py` once to
  create a new schema and application user. This requires local administrator
  access. Skip provisioning if already configured.
- Isolated Windows development instance — set DB_PORT=3307 in backend/.env.
  Run `& $py local_mysql.py` in a separate backend terminal with mysqld
  on PATH. Only start it when the isolated server is stopped. This is the
  configuration used for local end-to-end verification.

Continue in the backend terminal.

```powershell
& $py -m flask --app app db upgrade
& $py -m flask --app app db check
& $py run.py
```

In a second PowerShell terminal from the repository root:

```powershell
Set-Location frontend
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd ci
npm.cmd run dev
```

Open [the local app](http://localhost:5173). Check
[API health](http://localhost:5000/api/v1/health) before registering.
Use localhost consistently in the browser.

## Configuration and privacy

- [Frontend settings](frontend/.env.example) are public at build time.
  Set VITE_API_BASE_URL to http://localhost:5000/api/v1 in development.
  Use /api/v1 for the bundled image.
- [Backend settings](backend/.env.example) cover the server, database,
  frontend origin, upload size, allowed extensions, scoring and model.
  setup_env.py generates independent random keys and a local database
  password. It refuses to overwrite an existing file.
- Keep ENABLE_SEMANTIC_MATCHING=false for the tested baseline. The optional
  code path expects a separately installed sentence-transformers package and
  a locally cached all-MiniLM-L6-v2 model. Its configured weights are
  60% skills, 20% TF-IDF and 20% embeddings. This path is unverified.
- Resume content is sensitive. The server stores normalized text and
  extracted information for repeat comparisons. It does not retain an original
  uploaded file. Use History to delete it. Limit access to the database,
  development directory and backups. Do not commit secrets or real resumes.
- Scans require OCR outside this application. Complex layouts, unsupported
  skills, implied requirements and negated language can produce omissions
  or false matches. Candidate names are extracted conservatively from labels.
  Check the extracted facts before acting on any suggestion.

## Verification and release

See the [test commands](docs/testing.md), [delivery tracker](docs/progress.md),
[deployment guide](docs/deployment.md), [Postman collection](postman/Resume.postman_collection.json)
and [portfolio and interview notes](docs/portfolio.md).

<img src="docs/screenshots/mobile-history.png" width="320" alt="Mobile history with synthetic records">

## Future work

Evaluate the parser on a consented, annotated dataset, add OCR with
resource isolation, validate semantic matching, paginate long histories
and provide self-service account erasure.

## License

No project license has been selected. Obtain permission before redistributing.
Review the licenses of dependencies, including PyMuPDF, before publication.

Developed as a B.Tech Computer Science and Engineering portfolio project.
