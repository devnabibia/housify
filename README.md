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

Then deploy using the included `Procfile`. Run database migrations as a release/pre-deploy step:

```bash
flask --app manage:app db upgrade
```

Production mode fails at startup if `SECRET_KEY` or `DATABASE_URL` is missing. HTTPS deployments use secure session and remember-me cookies. The upload request limit is 8 MB.

### Important production considerations

- Uploaded photos currently use the application's local filesystem. Configure persistent storage or migrate uploads to object storage before running multiple replicas or relying on durable user uploads.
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
