# Housify

Housify is a Flask and PostgreSQL property marketplace. Property owners can publish homes, customers can browse listings, and visitors can request viewing appointments.

## Current capabilities

- Browse property listings and categories.
- Register and sign in as an agent.
- Publish property listings and upload photos.
- Create viewing time slots.
- Book property viewings.
- Maintain a basic agent profile.

## Technology

- Python 3.11
- Flask
- Flask-Login and Flask-WTF
- SQLAlchemy and Flask-Migrate
- PostgreSQL
- Gunicorn

## Local development

1. Install Python 3.11.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and set a unique `SECRET_KEY`.
5. Set `APP_ENV=development` and configure `DATABASE_URL` (SQLite is supported for local development).
6. Initialize or apply database migrations:

   ```bash
   flask --app manage:app db upgrade
   ```

7. Start the application:

   ```bash
   python manage.py
   ```

The development server listens on port 5000 by default.

## Production deployment

The application is configured to run behind Gunicorn. Set these environment variables in the hosting provider:

| Variable | Required | Description |
| --- | --- | --- |
| `APP_ENV` | Yes | Set to `production`. |
| `SECRET_KEY` | Yes | Long, random secret; never commit it. |
| `DATABASE_URL` | Yes | PostgreSQL connection URL. |
| `PORT` | Provider-managed | The platform's HTTP port. |
| `UPLOAD_FOLDER` | Recommended | Persistent directory for uploaded property and profile photos. On Railway, mount a volume at `/data` and set this to `/data/housify-uploads`. |

Then deploy using the included `Procfile`. Run database migrations as a release/pre-deploy step:

```bash
flask --app manage:app db upgrade
```

Production mode fails at startup if `SECRET_KEY` or `DATABASE_URL` is missing. HTTPS deployments use secure session and remember-me cookies. The upload request limit is 8 MB.

### Important production considerations

- Uploaded photos are stored in `UPLOAD_FOLDER` and served through a safe application route. For Railway, attach a persistent volume mounted at `/data` and set `UPLOAD_FOLDER=/data/housify-uploads`. The application creates the directory at startup. The `/healthz` endpoint checks database connectivity for platform health monitoring. Baseline security response headers and trusted Railway proxy handling are enabled. A single mounted volume is suitable for a single app replica; use shared object storage (such as S3-compatible storage) before scaling to multiple replicas.
- Review and test all booking flows before accepting real customer appointments.
- Configure database backups, monitoring, rate limiting, email delivery, and an explicit account recovery flow before public launch.
- Do not use development secrets or real customer data in test environments.

## Database migrations

Use Flask-Migrate commands through the Flask CLI:

```bash
flask --app manage:app db migrate -m "describe schema change"
flask --app manage:app db upgrade
```

## Contributing

Create a feature branch, run the application locally, and test the affected flows before opening a pull request.


### Railway deployment notes

1. Create or select the Housify Railway project and add a PostgreSQL service.
2. Deploy the repository from the `feature/production-hardening` branch only after reviewing and merging the pull request.
3. Set `APP_ENV=production`, `SECRET_KEY`, and `DATABASE_URL` (reference Railway's PostgreSQL `DATABASE_URL`).
4. Attach a persistent volume to the web service and mount it at `/data`.
5. Set `UPLOAD_FOLDER=/data/housify-uploads`.
6. Run `flask --app manage:app db upgrade` as a pre-deploy/release command before serving traffic.
7. Configure Railway health checks to use `/healthz`; it returns HTTP 200 only when the application can reach PostgreSQL.
8. Verify registration, login, listing creation, image upload, photo retrieval, and viewing bookings.

Do not store uploaded photos only in the container filesystem: container files can be replaced during redeploys.
