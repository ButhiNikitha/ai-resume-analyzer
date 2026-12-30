# API reference

The local root is `http://localhost:5000/api/v1`. The single-origin build uses
`/api/v1`. Send JSON unless uploading a resume. Successful responses are JSON
objects or an empty 204. Handled errors return `{"error":"message"}`.

Sign-up and login issue HttpOnly access and refresh JWT cookies. Use a cookie
jar. Copy the visible csrf_access_token cookie into X-CSRF-TOKEN on authenticated
POST, PATCH and DELETE requests. Refresh uses csrf_refresh_token instead.
The Axios interceptor coalesces concurrent refresh attempts and retries a
failed request once. Use the same hostname on both ports during development.
Always use HTTPS in production.

| Method and path | Input | Response |
|---|---|---|
| GET /health | Public | 200 after a database query |
| POST /register | name, email, password (12–128 characters) | 201 user and cookies |
| POST /login | email, password | 200 user and cookies |
| POST /refresh | Refresh cookies and header | 200 user and replacement access cookies |
| POST /logout | Access cookies and header | 200, clear cookies and invalidate all sessions |
| GET /profile | Access cookies | 200 id, name and email |
| PATCH /profile | name | 200 updated profile |
| PATCH /password | current, password | 200, replace current session and invalidate old sessions |
| POST /resumes | Multipart field file, one PDF or DOCX, up to 5 MiB | 201 id, filename, skills and info |
| GET /resumes/{id} | Owner | 200 extracted information and skills |
| DELETE /resumes/{id} | Owner | 204, cascading removal |
| POST /analyses | Job and resume fields below | 201 id and job_id |
| GET /jobs/{id} | Owner | 200 job snapshot and extracted requirements |
| GET /analyses | Owner | 200 rows newest first and saved resumes |
| GET /analyses/{id} | Owner | 200 score, component scores, explanation, skill groups, keywords, requirements and recommendations |
| DELETE /analyses/{id} | Owner | 204, delete associated job, comparisons and advice |

## Synthetic example

Use the actual id returned by the upload. Job submission, analysis and
recommendations share a single database transaction.

```json
{
  "resume_id": 1,
  "title": "Full Stack Developer",
  "company": "Example Labs",
  "description": "Required: Python, Flask, React, SQL. Preferred: Docker.",
  "required": "Python, Flask, React, SQL",
  "preferred": "Docker",
  "qualifications": "",
  "experience": ""
}
```

Only resume_id, title and description are mandatory. Title and company accept
150 characters each. The description accepts 20,000 characters and each
additional field accepts 500. Optional fields are explicit hints from the posting.

## Error handling

- 400 or 415 for malformed input or unsupported request media type
- 401 for invalid credentials, expired cookies or CSRF failure
- 403 for disallowed origins or an incorrect current password
- 404 for absent or inaccessible records
- 409 for conflicting registration
- 413 for a request over the transport limit
- 422 for invalid documents or unusable scoring text
- 429 when throttled
- 500 for an unexpected server failure

Run the complete [Postman collection](../postman/Resume.postman_collection.json)
in order. It uses generated account values and short-lived variables. Never
export cookies, local variable values or real credentials with a collection.
