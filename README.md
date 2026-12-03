# The Journal - Django Blog CMS

A polished, responsive Django blog and article management system.

## Features

- Published and draft stories
- Categories and featured articles
- Full-text search
- Comments
- Author dashboard
- Story create, edit, and delete workflows
- Django authentication and registration
- Responsive magazine-style interface
- Django admin integration

## Setup

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

For production, set a unique `DJANGO_SECRET_KEY` environment variable and configure
`DEBUG` and `ALLOWED_HOSTS` for your deployment environment.

To use the Django admin:

```bash
python manage.py createsuperuser
```
