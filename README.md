# Data Recheck

Data Recheck is a Django app for reporting data-quality problems and tracking them through repair and verification.

## Features

- Dashboard counts for open, in-progress, recheck-pending, and verified issues
- Issue reports with dataset, column, problem type, severity, expected/observed values, and affected-row count
- Search and status/severity filters
- A guided status workflow: Open → In progress → Fixed → Verified
- Required fix and recheck notes, plus a status-change audit trail
- Django admin support

## Run locally

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

To manage records through Django admin, create an administrator:

```powershell
python manage.py createsuperuser
```

For deployment, set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`, and
`DJANGO_ALLOWED_HOSTS` to a comma-separated list of trusted host names.

## Tests

```powershell
python manage.py test
```
