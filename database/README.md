# MySQL storage

The initial migration is backend/migrations/versions/70afe2f6ddd3_create_resume_analysis_schema.py.
Run migrations from backend with the application environment loaded.
schema.sql is the equivalent initial MySQL DDL for review. Do not apply both.

```mermaid
erDiagram
  users ||--o{ resumes : owns
  users ||--o{ job_descriptions : submits
  resumes ||--o{ extracted_skills : contains
  resumes ||--o{ job_descriptions : targets
  job_descriptions ||--o| analyses : generates
  analyses ||--o{ skill_matches : classifies
  analyses ||--o{ recommendations : orders
  users {
    int id PK
    string email UK
    string name
    string password_hash
    int version
  }
  resumes {
    int id PK
    int user_id FK
    string filename
    text text
    json info
  }
  extracted_skills {
    int id PK
    int resume_id FK
    string name
    string category
  }
  job_descriptions {
    int id PK
    int user_id FK
    int resume_id FK
    string title
    string company
    text description
    json requirements
  }
  analyses {
    int id PK
    int job_id FK,UK
    float score
    json scores
    json keywords
    string explanation
  }
  skill_matches {
    int id PK
    int analysis_id FK
    string kind
    string name
  }
  recommendations {
    int id PK
    int analysis_id FK
    int position
    text text
    string url
  }
```

All records have a creation timestamp. Indexed foreign keys cascade on deletion.
The API derives job ownership from a resume owned by the signed-in user.
A new comparison creates a distinct job snapshot and one report. Deleting
the job removes that report, its skill comparisons and advice. Removing a
resume also removes all its jobs and extracted skills. Unique constraints
prevent duplicate skills per resume, duplicate comparison items and duplicate
roadmap positions. The score constraint enforces the inclusive 0–100 range.

The application retains normalized text for subsequent comparisons, extracted
contact and section details, filenames, and submitted job information. Restrict
access to backups and use encrypted disks. Deleted rows may remain in backups
until the provider's retention window expires.

## Local provisioning

The optional Windows helper local_mysql.py creates a private instance at
backend/instance/mysql-dev on loopback port 3307. Set DB_PORT=3307 in the
local .env when using it. Keep the instance directory private, including
the MySQL initialization log. Never sync it to source control.

For the existing MySQL service use DB_PORT=3306 and run
`.\.venv\Scripts\python.exe provision.py` once from backend. The prompt
uses a hidden local administrator password. The script refuses an existing
application account or schema. It grants schema-level DDL for migrations
and DML to resume_app. For production use separate migration and runtime
accounts, retaining only SELECT, INSERT, UPDATE and DELETE at runtime.
Use a new schema, never a shared one. Run `flask --app app db upgrade`
then `flask --app app db check` with the virtual environment active.
Back up before upgrades and test restores on a separate instance.
