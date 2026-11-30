# Personal Book Tracker: Application Build Process

This guide explains how the application is put together, how to run and verify
it, and how to prepare it for deployment. The project is a Django application
that lets registered users manage their own reading lists.

## 1. Set up the project

The project is organized into two main Python packages:

- `booktracker/` contains project-wide Django settings, root URL routing, and
  the WSGI entry point.
- `books/` contains the book model, forms, views, URL routes, admin setup,
  signals, and tests.

HTML templates are in `templates/`, and the stylesheet is in `static/`.
Dependencies are listed in `requirements.txt`.

Create and activate a virtual environment, then install the dependencies:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell, activate it with:

```powershell
.venv\Scripts\Activate.ps1
```

## 2. Configure Django

`booktracker/settings.py` configures installed Django apps, middleware,
templates, authentication redirects, static files, databases, and caching.

For local development, the application uses SQLite and an in-memory cache by
default. Settings can be supplied through environment variables. In a
deployment, set a private `SECRET_KEY`, `DEBUG=0`, and suitable
`ALLOWED_HOSTS`. Do not commit `.env`; use `.env.example` as a reference for
the variables needed by the Compose deployment.

## 3. Define the book data

`books/models.py` defines the `Book` database model. Each book belongs to a
Django user and stores its title, author, optional notes, reading status, and
creation/update timestamps. The available statuses are "Want to read",
"Currently reading", and "Finished".

The owner relationship allows the application to separate users' data.
`books/admin.py` registers books in Django admin with useful search and filter
options.

After model changes, create and apply database migrations:

```sh
python manage.py makemigrations
python manage.py migrate
```

The initial schema is already provided in `books/migrations/0001_initial.py`.

## 4. Validate book form input

`books/forms.py` uses a Django `ModelForm` for adding and editing books. It
trims whitespace from titles and author names, rejects values that are empty
after trimming, and displays field-specific validation errors.

## 5. Implement application behavior and routes

`books/views.py` contains the application request handlers:

- The list view shows the signed-in user's books and status counts.
- Create, update, and delete views manage books and display confirmation or
  success/error messages.
- The sign-up view creates an account and signs the new user in.
- The summary view returns the signed-in user's book counts as JSON.

Book list and edit/delete queries are restricted to the current user. This
means a user cannot access another user's book by changing a book ID in the
URL. `books/urls.py` maps book and summary URLs to these views, while
`booktracker/urls.py` includes Django's authentication URLs and the admin.

## 6. Build the interface

Templates in `templates/` render the shared page layout, book list, book
forms, delete confirmation, sign-up, and login pages. `static/css/site.css`
provides the application styles.

Django renders the pages on the server. Forms submit changes with POST
requests and include Django's CSRF protection. Logout is also configured as a
POST action.

## 7. Keep summary data current

`books/signals.py` listens for book saves and deletions. It logs the change
and clears the affected user's cached summary. The JSON summary endpoint
caches its counts for a short period; locally this uses Django's in-memory
cache, while Compose configures Redis so application workers share a cache.

## 8. Run the application locally

Apply migrations, optionally create an admin account, and start Django:

```sh
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Create an account, add books, and try changing
their reading statuses. The admin site is at
<http://127.0.0.1:8000/admin/>.

## 9. Verify the application

Run the automated tests and Django's configuration checks:

```sh
python manage.py test
python manage.py check
```

The tests cover user-specific book lists and summaries, preventing users from
editing or deleting someone else's book, refreshing cached counts after
updates, and rejecting blank titles.

## 10. Run with Docker Compose

Copy the example environment file, then edit `.env` with a unique database
password, a long random secret key, and the correct host settings:

```sh
cp .env.example .env
```

Start the services:

```sh
docker compose up --build -d
docker compose logs -f web
```

Compose starts the Django/Gunicorn web service, PostgreSQL, and Redis. The web
service waits for its dependencies and applies migrations before starting.
PostgreSQL data is stored in the `postgres_data` named volume. Back up
important database data before changing or removing volumes.

## 11. Push the project to GitHub

Create an empty GitHub repository (do not initialize it with another README,
license, or `.gitignore`). From the project folder, connect the local
repository and push the `master` branch:

```sh
git remote add origin https://github.com/YOUR-USERNAME/REPOSITORY-NAME.git
git push -u origin master
```

For later changes, stage and commit the files before pushing:

```sh
git add .
git commit -m "Describe the change"
git push
```
