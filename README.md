# django-audit-logs demo

Demo project for the audit-logging feature in [djangondor](../djangondor):
`AuditLogMixin` / `AuditableBaseTimestampModel` / `AuditableUUIDBaseTimestampModel`.
Add one to any model and every save/delete logs who did it, which fields
changed (old → new), a reference to the object, and when.

This repo has no audit-log code of its own — it's a consumer of the
`djangondor` library, installed as an editable local dependency. `demo/`
wires it into an `Article` model with a full CRUD UI so the behavior is
easy to see and click through.

## Run the demo

```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

`requirements.txt` installs `djangondor` via `-e ../djangondor` — this repo
and `djangondor` are expected to be sibling directories.

## How it's wired up (`config/settings.py`)

```python
INSTALLED_APPS = [
    ...,
    "djangondor",
    "demo",
]

MIDDLEWARE = [
    ...,
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "djangondor.middleware.CurrentUserMiddleware",
    ...,
]
```

## How it's used (`demo/models.py`)

```python
from djangondor.models import AuditableBaseTimestampModel

class Article(AuditableBaseTimestampModel):
    title = models.CharField(max_length=200)
    ...
```

## Reading the logs (`demo/views.py`)

```python
from django.contrib.contenttypes.models import ContentType
from djangondor.models import AuditLog

AuditLog.objects.filter(
    content_type=ContentType.objects.get_for_model(Article),
    object_id=article.pk,
)
```

Each row: `.user`, `.action` (`create`/`update`/`delete`), `.created_at`,
`.changes` — a dict of `{field: {"old": ..., "new": ...}}` for only the
fields that changed (empty on delete). Also readable in `/admin/`
(registered read-only).

For the mixin's own documentation, limits, and how to add it to a
*different* project, see the [djangondor README](../djangondor/README.rst)
and docstrings in `djangondor/models.py` / `djangondor/middleware.py`.
