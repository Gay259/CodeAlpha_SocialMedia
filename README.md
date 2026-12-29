# Social Media Platform

A small Django social media app with user profiles, posts, comments, likes, and follows.

## Features

- Register, log in, and log out
- Create and edit a profile with a bio and profile-picture URL
- View public profiles and follow or unfollow users
- Create posts, comment on posts, and like or unlike posts
- Responsive HTML/CSS interface with JavaScript character counters

## Requirements

- Python 3.12 or newer
- pip

## Run locally on Windows

From the project directory, create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies, apply database migrations, and run the checks:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py test
```

Start the development server:

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser and register an account.

## Configuration and security

The default settings are for local development and use SQLite. If no key is provided, a temporary key is generated for local development; this can invalidate sessions when the server restarts. For a deployment, set `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=False`, and set `DJANGO_ALLOWED_HOSTS` to the host names serving the app. Do not commit `.env` files, production secrets, the local database, or virtual environments.

## Deploy to PythonAnywhere

Create a PythonAnywhere account and a Python 3.12 web app. After the project is available in your account, open a Bash console in the project directory and run:

```bash
python3.12 -m venv ~/socialmedia-venv
source ~/socialmedia-venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

In the Web tab, set the virtualenv to `~/socialmedia-venv` and edit the WSGI configuration file. Add the project directory to `sys.path`, then set the deployment environment before creating the WSGI application:

```python
import os
import sys

project_home = '/home/<your-username>/CodeAlpha_SocialMedia'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ['DJANGO_SECRET_KEY'] = '<a-long-random-secret>'
os.environ['DJANGO_DEBUG'] = 'False'
os.environ['DJANGO_ALLOWED_HOSTS'] = '<your-username>.pythonanywhere.com'
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'socialmedia.settings')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

Generate a secret locally with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` and keep it private. In the Web tab's Static files section, map `/static/` to `/home/<your-username>/CodeAlpha_SocialMedia/staticfiles`. Reload the web app; its URL will be `https://<your-username>.pythonanywhere.com/`.

The SQLite database is stored in the project directory and persists on the PythonAnywhere filesystem. Back it up regularly. Do not commit the database or deployment secret to GitHub.
