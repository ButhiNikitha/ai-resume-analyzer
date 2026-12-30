# React frontend

See the [root setup](../README.md) for Flask and MySQL. From this directory
use npm.cmd ci, copy .env.example to .env if absent, and run npm.cmd run dev.
The default browser origin is http://localhost:5173. Only public values
belong in VITE_ settings.

src/App.jsx defines the routes. src/context/Auth.jsx restores the profile
on load. src/routes/Workspace.jsx protects the signed-in views.
src/services/api.js uses credentials, CSRF headers and a single pending
refresh request. The API checks ownership independently of the browser.

Run npm.cmd run lint -- --deny-warnings and npm.cmd run build.
See [browser tests](../docs/testing.md) for synthetic fixtures and the
database-backed flow. The root Dockerfile serves the SPA and API together.
