# AI Resume Analyzer frontend

Run these PowerShell commands from the frontend directory with Node 24.
Keep existing local settings when updating a checkout.

~~~powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd ci
npm.cmd run dev
~~~

Open http://localhost:5173. React Router serves the landing page at /
and shows a recovery link for unknown paths. Vercel should use frontend
as its project root so vercel.json handles direct visits.

## API configuration

Only put public values in VITE_ variables. The shared Axios client in
src/services/api.js accepts relative API paths, sends credentials and
uses the Flask JWT access CSRF cookie. The default API root is
http://localhost:5000/api/v1 with a 30 second timeout. The landing page
makes no backend requests. Cookie and CSRF integration still needs testing
with Flask.

## Verification

Run npm.cmd run lint and npm.cmd run build, then npm.cmd run preview.
Check widths of 320, 390, 768, 769, 1024 and 1440 CSS pixels.
Verify four feature cards and three steps, no horizontal overflow,
and a collapsible menu through 768px. Select Features and confirm the
menu closes and the URL ends in #features. Visit /missing to verify
the 404 page and follow Back to home.
