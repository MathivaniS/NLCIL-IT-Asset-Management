# NLCIL IT Asset Management System

A Django web application for managing company IT assets and employee allocations.

## Features

- Separate employee and administrator login modes
- Employee account registration and profile details
- Employee view of their own allocated assets
- Admin asset inventory with available, allocated, maintenance, and retired totals
- Asset assignment to employees and maintenance records
- Employee remarks and suggestions

## Technology

- Python and Django
- MySQL
- HTML, CSS, and Bootstrap

## Requirements

- Python 3.10 or later
- MySQL Server
- A MySQL database and account for this application

## Setup on Windows PowerShell

Clone or download this repository, then run these commands from the project root:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-local.txt
```

If PowerShell blocks activation, allow scripts for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Create a MySQL database, for example:

```sql
CREATE DATABASE nlcil_itam CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Set the Django and database settings in the current PowerShell session. Use your own secret key and MySQL credentials:

```powershell
$env:DJANGO_SECRET_KEY = "replace-with-a-long-random-secret"
$env:DJANGO_DEBUG = "true"
$env:DJANGO_ALLOWED_HOSTS = "127.0.0.1,localhost"
$env:DB_NAME = "nlcil_itam"
$env:DB_USER = "root"
$env:DB_PASSWORD = "your-mysql-password"
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3306"
```

Apply migrations, create an administrator, and start the development server:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in a browser. The environment variables above only last for the current terminal session.

## Deploy publicly on Render

The repository includes `render.yaml` and `build.sh` for a Render Blueprint deployment. Render will create a Django web service and a PostgreSQL database; local development continues to use MySQL when `DATABASE_URL` is not set. `requirements.txt` contains the hosted dependencies, while `requirements-local.txt` adds the MySQL driver for local development.

1. Push this project to a GitHub repository. Do not commit `venv/`, passwords, or private employee data.
2. Sign in to Render and create a new Blueprint from that GitHub repository. Review the services and plans before applying them.
3. After the deploy succeeds, open the web service's `onrender.com` URL. The service runs migrations and collects static files during its build.

The Blueprint currently selects Render's free plans for a demo. Free web services can sleep when idle, and free PostgreSQL databases expire 30 days after creation. Choose paid plans in Render if the site and its records need to stay continuously available. Render describes these free-plan limits in its [free deployment documentation](https://render.com/docs/free).

The hosted PostgreSQL database starts empty; this deployment does not copy records from your local MySQL database. To create an admin on the hosted database, set `DATABASE_URL` locally to the database's external connection URL from Render, then run `python manage.py createsuperuser`. Keep the URL private and unset it afterward.

For Render's current Django deployment steps, see [Deploy a Django App on Render](https://render.com/docs/deploy-django).

## Project layout

```text
accounts/       Employee accounts, authentication, and remarks
assets/         Asset and maintenance models, views, and forms
config/         Django project settings and URL configuration
templates/      Django HTML templates
static/         CSS and other static files
manage.py       Django management entry point
requirements.txt Python dependencies
```

Database migration files are included in each app's `migrations/` folder and should be committed to GitHub.

## GitHub notes

Commit the Django source, templates, static files, migrations, `requirements.txt`, `.gitignore`, and this README. Do not upload the virtual environment, database credentials, secret keys, or private employee data. The development server is for local development and does not publish the site to the public internet.
