# Personal Book Tracker

A Django application for keeping a private reading list. Accounts can add books, set their reading status, and manage only the books they own. PostgreSQL is used by the deployment Compose setup; a local SQLite database is convenient for development.

## Features

- Sign up, log in, and log out using Django authentication.
- Create, list, edit, and delete books with title, author, optional notes, and reading status.
- Book queries are filtered by the signed-in owner. Missing or another user's book IDs return `404`.
- Title and author validation, CSRF-protected POST forms, and success/error messages.
- Book counts and an empty state in shared templates.
- Book save/delete signals log changes and invalidate that user's cached summary.
- Shared Redis cache in the deployment so invalidation is consistent across app workers.
- Authenticated JSON summary at `/api/summary/`.
- Django admin registration, migrations, and ORM.

## Run locally

Python 3.12+ is recommended (the Docker image uses Python 3.12).

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The local server uses SQLite unless `DATABASE_URL` is set. Open <http://127.0.0.1:8000/>. Never use the development-only fallback key or `DEBUG=1` in a public deployment.

## Deploy with Compose

Copy `.env.example` to `.env`. Set a long random `SECRET_KEY`, a unique strong `POSTGRES_PASSWORD`, and production `ALLOWED_HOSTS`; add the HTTPS origin to `CSRF_TRUSTED_ORIGINS` when serving behind TLS. Keep `.env` private and do not commit it.

```sh
cp .env.example .env
# Edit .env with private, deployment-specific values.
docker compose up --build -d
docker compose logs -f web
```

Compose runs migrations before starting Gunicorn, uses Redis for shared summary caching, and stores PostgreSQL data in the named `postgres_data` volume. Back up that volume/database before upgrades or removal.

### Publish the image to Docker Hub

The image is published at [`mitharshana13/personal-book-tracker:latest`](https://hub.docker.com/r/mitharshana13/personal-book-tracker). The `.env.example` uses this image name. To publish a new version, authenticate with `docker login`, then run:

```sh
docker compose build web
docker compose push web
```

To deploy only the published image on another host, copy `.env.example` to `.env`, set deployment-specific secrets/hosts, remove the `build: .` line from the `web` service, and run `docker compose pull web && docker compose up -d`. Docker Hub credentials may be needed for private images; do not put them in the project or `.env`.

## Routes

| Method | URL | Purpose | Typical response |
| --- | --- | --- | --- |
| GET | `/` | List this user's books and counts | `200` |
| GET, POST | `/accounts/signup/` | Sign up | `200`, then `302` |
| GET, POST | `/accounts/login/` | Log in | `200`, then `302` |
| POST | `/accounts/logout/` | Log out (CSRF protected) | `302` |
| GET, POST | `/books/add/` | Show and create a book | `200`, then `302`; invalid input `200` with errors |
| GET, POST | `/books/<id>/edit/` | Show and update an owned book | `200`, then `302`; missing/not owned `404` |
| GET, POST | `/books/<id>/delete/` | Confirm and delete an owned book | `200`, then `302`; missing/not owned `404` |
| GET | `/api/summary/` | Current user's cached counts as JSON | `200`; anonymous requests redirect to login |
| GET | `/admin/` | Django administration | `200` when authorized |

`200 OK` means the request was handled; `302 Found` redirects after a successful form submission; `404 Not Found` avoids exposing another account's book; `403 Forbidden` is returned for a failed CSRF check; `400 Bad Request` can indicate malformed input. Invalid forms are rendered with `200` and field-specific messages.

## Browser and server request flow

The browser renders the HTML and CSS (the frontend) and submits HTTP requests to Django. Django resolves each URL, checks authentication/CSRF where applicable, runs view logic and validation (the backend), and reads or writes through the ORM. PostgreSQL persists deployed records. Django renders a template or returns JSON, then sends an HTTP status and response to the browser. Templates contain presentation logic (loops/conditions); authorization and data rules stay on the server.

Use `GET` to read pages/data and `POST` to submit mutations. Forms include Django's CSRF token; logout is also a POST. The summary endpoint is read-only and returns JSON similar to:

```json
{"total": 3, "want_to_read": 1, "reading": 1, "read": 1}
```

## Data model and SQL basics

`Book.id` is the primary key. `Book.owner_id` is a foreign key to the user's primary key, with cascade deletion when a user is removed. Each row also stores title, author, notes, status, and timestamps. The database enforces the relationship; views additionally scope every book operation to the signed-in owner.

Examples (PostgreSQL):

```sql
-- Read a user's books
SELECT id, title, author, status FROM books_book WHERE owner_id = 1;

-- Add a book (normally done through the ORM)
INSERT INTO books_book (owner_id, title, author, notes, status, created_at, updated_at)
VALUES (1, 'Dune', 'Frank Herbert', '', 'want_to_read', NOW(), NOW());

-- Change its status
UPDATE books_book SET status = 'reading', updated_at = NOW() WHERE id = 1 AND owner_id = 1;

-- Delete an owned book
DELETE FROM books_book WHERE id = 1 AND owner_id = 1;
```

Use Django migrations to evolve the schema (`python manage.py makemigrations`, then `python manage.py migrate`); avoid manual production schema edits.

## Tests and checks

```sh
python manage.py test
python manage.py check
```
