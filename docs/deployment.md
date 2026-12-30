# Release guide

Deployment is pending. No live URL has been assigned. The following is a
candidate configuration, subject to account access and budget approval.

## Architecture and costs

The root Dockerfile builds Vite with a relative API base. Waitress serves
the Flask application, compiled assets and history fallback on one origin.
This keeps the CSRF cookie readable by the frontend without cross-site
cookies. Keep the two separate development ports for hot reload.

- [Render Python hosting](https://render.com/hosting/python) lists always-on
  service from USD 7/month. The [blueprint specification](https://render.com/docs/blueprint-spec)
  requires paid compute for pre-deploy migration commands. Check peak native
  parser and scikit-learn memory before selecting a production size.
- [DigitalOcean Managed MySQL pricing](https://docs.digitalocean.com/products/databases/mysql/details/pricing/)
  lists single-node development clusters from USD 15/month. High availability
  starts with a USD 30 primary and at least one USD 30 standby.
  Check transfer, taxes and region before provisioning.
- [Vercel Hobby](https://vercel.com/docs/plans/hobby) offers a free personal
  frontend option. A split deployment needs a same-origin API proxy and
  an upload limit that accommodates the entire multipart request. The
  existing frontend/vercel.json handles SPA routing only.

## Before publishing

1. Create a private repository if needed. Review git status, the staged names
   and the repository history for private data. Keep .env, instance, real
   documents, certificates and test artifacts private.
2. Provision MySQL privately. Create ai_resume_analyzer and resume_app.
   Restrict incoming connections to the application or private network.
   Enable backups, test restore and download the provider CA as a secret file.
   Confirm that the platform permits the selected database connection and
   budget for cross-provider egress. Use UTC.
3. Review render.yaml. Set the external FRONTEND_URL to the exact HTTPS origin
   without a trailing slash. Set DB_HOST to the certificate hostname, DB_PORT
   to the assigned port, DB_USER, DB_NAME and DB_PASSWORD. Supply ca.pem at
   /etc/secrets/ca.pem. Never use the local keys. Generate two independent
   random keys of at least 32 bytes. Use APP_ENV=production and FLASK_DEBUG=0.
4. Deploy a staging service first. Confirm the image builds on Linux.
   The blueprint runs migrations using the configured database credentials.
   For least privilege move the migration to a separate protected release job
   with a DDL account, remove the inline migration command and use a DML-only
   web account. Take a backup first. Verify the current revision with
   `flask --app app db current` and schema parity with `flask --app app db check`.
5. Require HTTPS. Check that HTTP redirects before login and that access and
   refresh cookies are Secure, HttpOnly and SameSite=Lax. Verify the external
   origin rejection, CSRF failure and account separation tests in staging.
   Rate limiting currently uses a per-process store. Before scaling, configure
   a shared supported limiter backend and a verified proxy client-IP policy.
   Do not trust arbitrary forwarding headers.
6. Enable CI on GitHub. The verify workflow uses disposable MySQL, pytest,
   Vite, Playwright, Newman and an image build. The deploy job remains off
   until ENABLE_DEPLOY is true and RENDER_DEPLOY_HOOK is stored in a protected
   production environment. Require a reviewer and restrict deployments to
   main. A hook invocation only triggers a build. Verify the deployed commit
   and wait for a successful release before announcing availability.

## Smoke checks

From PowerShell, set DEMO_ORIGIN to the approved HTTPS origin.

```powershell
Invoke-RestMethod "$env:DEMO_ORIGIN/api/v1/health"
Invoke-WebRequest "$env:DEMO_ORIGIN/dashboard" -UseBasicParsing | Select-Object StatusCode
```

Create a synthetic user and run the flow in frontend/tests/live.spec.js
against staging. Check both formats, scoring, empty results, recommendations,
reload, history filters, deletion, logout and mobile navigation. Review logs
for accidental sensitive data. Record the verified URL and date only after
the checks succeed. If a deployment fails, pause traffic and restore the
last compatible application image. Restore a tested backup to a separate
database if a migration is incompatible. Never blindly downgrade a database
that contains user records.

## Release risks

Load limits are conservative local defaults. Benchmark concurrent uploads
and isolate native document parsing in a resource-limited worker before
opening the service to untrusted public traffic. Arrange external security
review, dependency and license review, data retention, account deletion and
privacy notices for your intended audience. The optional embedding model is
disabled. It requires separate capacity testing and model provisioning.
