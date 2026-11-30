# Personal Book Tracker: Command Reference

Run these commands from the project folder. Replace placeholder usernames,
repository names, and URLs with your own values. Never paste passwords or
secret keys into commands or commit them to Git.

## Set up and run locally

Create a Python virtual environment and install the project dependencies:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

In Windows PowerShell, activate the virtual environment with:

```powershell
.venv\Scripts\Activate.ps1
```

Run migrations, create an administrator account if needed, and start the
development server:

```sh
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Run the automated tests and Django configuration check:

```sh
python manage.py test
python manage.py check
```

## Configure Git and push to GitHub

Check your Git author settings:

```sh
git config --global user.name
git config --global user.email
```

If needed, set them to your name and email:

```sh
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Create an empty repository on GitHub. Connect it the first time with:

```sh
git remote add origin https://github.com/GITHUB_USERNAME/REPOSITORY_NAME.git
```

If `origin` already exists, update it instead of adding it again. Copy the
exact HTTPS URL from the GitHub repository page:

```sh
git remote set-url origin https://github.com/GITHUB_USERNAME/REPOSITORY_NAME.git
git remote -v
```

Stage and commit changes, then push the `master` branch:

```sh
git add .
git commit -m "Describe the change"
git push -u origin master
```

For later commits, push with:

```sh
git push
```

## Build and publish the Docker image

Create a repository on Docker Hub, then sign in from the terminal:

```sh
docker login
```

Build the image from the project folder and push it. Use the same image name
for both commands:

```sh
docker build -t DOCKERHUB_USERNAME/personal-book-tracker:latest .
docker push DOCKERHUB_USERNAME/personal-book-tracker:latest
```

Check that the image is present locally:

```sh
docker image ls
```

Verify that Docker Hub can serve the image by pulling it:

```sh
docker pull DOCKERHUB_USERNAME/personal-book-tracker:latest
```

You can also view the repository under **My Hub → Repositories** on
<https://hub.docker.com/>.

## Run with Docker Compose

Copy the example environment file and edit `.env` with deployment-specific
values. Do not commit `.env`:

```sh
cp .env.example .env
```

Build the services and start them in the background:

```sh
docker compose up --build -d
```

Follow the web service logs:

```sh
docker compose logs -f web
```

If publishing with Compose, first set `DOCKERHUB_IMAGE` in `.env` to
`DOCKERHUB_USERNAME/personal-book-tracker:latest`, then run:

```sh
docker compose build web
docker compose push web
```
