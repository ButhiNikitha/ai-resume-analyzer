# Test guide

Use only synthetic data. Local backend unit and endpoint tests use SQLite
in memory. The live Playwright flow requires the dedicated MySQL schema,
migrations and a running server. It creates a random test account and
deletes its resumes and reports. Test accounts remain in the test schema.
The Postman collection also creates a new synthetic account on each run.

From the repository root in PowerShell, after setup and starting the API:

```powershell
Push-Location backend
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m flask --app app db check
Pop-Location
Push-Location frontend
npm.cmd run lint -- --deny-warnings
npm.cmd run build
$env:LIVE_API = "1"
npx.cmd playwright test
Pop-Location
npx.cmd --yes newman@6.2.3 run postman/Resume.postman_collection.json
```

On Windows the Playwright configuration uses Chrome. On Linux install
Chromium with `npx playwright install --with-deps chromium`. UI tests
intercept API calls with synthetic data. The live test never intercepts
requests. Set SCREENSHOTS=1 only to regenerate the synthetic portfolio
screenshots. Keep production credentials out of the test environment.

## Single-origin rehearsal

With the dedicated database running, execute these commands from the root.
The output directory below is reserved for generated browser assets.

```powershell
$env:Path = "$PWD\backend\.venv\Scripts;$env:Path"
$env:VITE_API_BASE_URL = "/api/v1"
$env:INTEGRATED_UI = "1"
$env:LIVE_API = "1"
Push-Location frontend
npm.cmd run build -- --outDir ../backend/public
npx.cmd playwright test
Pop-Location
Remove-Item Env:INTEGRATED_UI, Env:LIVE_API, Env:VITE_API_BASE_URL
```

Vite warns that an external output directory is retained. The test loads
the newly built index and its hashed assets. The Docker build copies a
fresh dist directory. Playwright starts a temporary Waitress server on 5050.

## Scope

The fixtures exercise alias boundaries, related skills, missing requirements,
real cosine similarity, recommendation order, corruption, image-only PDFs,
password protection, upload limits, account isolation and cookie replay.
These checks establish functional behavior on specific examples. They do
not estimate accuracy on a representative population of resumes.
Newman 6.2.3 emits a Node 24 fs.F_OK deprecation warning and its transient
dependencies include deprecated packages. It is a separate test tool and
is excluded from runtime dependencies.
