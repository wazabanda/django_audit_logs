from django.db import models
from django.urls import reverse

from djangondor.middleware import get_current_request, get_current_view_source
from djangondor.models import (
    AbstractAuditLog,
    AuditableBaseTimestampModel,
    AuditableUUIDBaseTimestampModel,
    BaseTimestampModel,
)


def _current_client_ip():
    request = get_current_request()
    return getattr(request, "META", {}).get("REMOTE_ADDR") if request else None


def _current_view_source():
    # CharField (not null=True) can't store the None get_current_view_source()
    # returns outside a request / before URL resolution
    return get_current_view_source() or ""


class CustomAuditLog(AbstractAuditLog):
    """Demo's own `AUDIT_LOG_MODEL` (see settings.py `AUDIT_LOG_MODEL`) — proves
    `AbstractAuditLog` can be subclassed for custom fields instead of using
    djangondor's default `AuditLog` table. `AuditLogMixin` only ever sets
    content_type/object_id/action/changes/user, so extra fields like `client_ip` and
    `source` fill themselves in via a `default=` callable reading request-scoped
    context, same pattern `get_current_user()` uses internally.

    `source` records which view/viewset made the change (e.g.
    "ArticleViewSet.partial_update") — the "at what point was this changed" context,
    distinct from "who changed it"."""

    client_ip = models.GenericIPAddressField(null=True, blank=True, default=_current_client_ip)
    source = models.CharField(max_length=200, blank=True, default=_current_view_source)

    def __str__(self):
        return f"{super().__str__()} from {self.client_ip or 'unknown'}"


class Article(AuditableBaseTimestampModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("demo:article-list")


class Author(models.Model):
    """Plain (not audited) — managed in /admin/, exists as a FK target for Book."""

    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Book(AuditableUUIDBaseTimestampModel):
    """A more complicated audited model: UUID pk, a ForeignKey, Decimal, Date,
    Boolean and choices fields all in one, to exercise AuditLogMixin beyond plain
    CharFields."""

    class Genre(models.TextChoices):
        FICTION = "fiction", "Fiction"
        NONFICTION = "nonfiction", "Non-fiction"
        REFERENCE = "reference", "Reference"

    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=200)
    genre = models.CharField(max_length=10, choices=Genre.choices, default=Genre.FICTION)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    published_date = models.DateField(null=True, blank=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("demo:book-list")



class TestModel(AuditableBaseTimestampModel):
    name = models.CharField(max_length = 50)
    
    