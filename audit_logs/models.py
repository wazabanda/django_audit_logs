import uuid

from django.apps import apps as django_apps
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ImproperlyConfigured
from django.core.serializers.json import DjangoJSONEncoder
from django.db import models

from .middleware import get_current_user


class Action(models.TextChoices):
    CREATE = "create", "Create"
    UPDATE = "update", "Update"
    DELETE = "delete", "Delete"


class AbstractAuditLog(models.Model):
    """Base fields for an audit log entry. Subclass this directly (instead of the
    default `AuditLog`) for custom fields/behavior, then point
    `settings.AUDIT_LOG_MODEL` at it (`"app_label.ModelName"`, same convention as
    `AUTH_USER_MODEL`)::

        # myapp/models.py
        from audit_logs.models import AbstractAuditLog

        class CustomAuditLog(AbstractAuditLog):
            reason = models.TextField(blank=True)

        # settings.py
        AUDIT_LOG_MODEL = "myapp.CustomAuditLog"
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.CharField(max_length=255)
    content_object = GenericForeignKey("content_type", "object_id")

    action = models.CharField(max_length=10, choices=Action.choices)
    changes = models.JSONField(default=dict, blank=True, encoder=DjangoJSONEncoder)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ["-timestamp"]
        indexes = [models.Index(fields=["content_type", "object_id"])]

    def __str__(self):
        return f"{self.get_action_display()} {self.content_type} #{self.object_id} @ {self.timestamp}"


class AuditLog(AbstractAuditLog):
    """Default `AUDIT_LOG_MODEL`. Swap it out via `settings.AUDIT_LOG_MODEL` and a
    subclass of `AbstractAuditLog` — see that class's docstring."""

    class Meta(AbstractAuditLog.Meta):
        swappable = "AUDIT_LOG_MODEL"


def get_audit_log_model():
    """Return the `AUDIT_LOG_MODEL` — `audit_logs.AuditLog` unless overridden in
    settings, same convention as `django.contrib.auth.get_user_model()`."""
    model_label = getattr(settings, "AUDIT_LOG_MODEL", "audit_logs.AuditLog")
    try:
        return django_apps.get_model(model_label, require_ready=False)
    except ValueError:
        raise ImproperlyConfigured("AUDIT_LOG_MODEL must be of the form 'app_label.ModelName'")
    except LookupError:
        raise ImproperlyConfigured(
            f"AUDIT_LOG_MODEL refers to model '{model_label}' that has not been installed"
        )


def _model_tracked_fields(model):
    # .attname, not .name: for a ForeignKey, .name is e.g. "customer" and getattr()
    # on it returns the related *instance* (not JSON-serializable, and not what
    # .values() returns for the same field) — .attname is "customer_id" on both sides
    # auto_now fields (e.g. an updated-at column) change on every save and would
    # otherwise show up as noise in every diff
    return [f.attname for f in model._meta.fields if f.attname != "id" and not getattr(f, "auto_now", False)]


class AuditLogMixin(models.Model):
    """Add to any model to log every save/delete: who did it, what fields
    changed (old/new), and when. Model-agnostic — works with any PK type.

    Limitation: only hooks `save()`/`delete()` — `QuerySet.bulk_create`, `bulk_update`,
    `update`, `delete` bypass both and are not audited. Use `bulk_create`/`bulk_update`
    from `.bulk` for audited equivalents of the two bulk manager methods.
    """

    class Meta:
        abstract = True

    def _tracked_fields(self):
        return _model_tracked_fields(type(self))

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        old = (
            {}
            if is_new
            else type(self)
            .objects.filter(pk=self.pk)
            .values(*self._tracked_fields())
            .first()
            or {}
        )
        super().save(*args, **kwargs)
        new = {f: getattr(self, f) for f in self._tracked_fields()}
        if is_new:
            changes = {f: {"old": None, "new": v} for f, v in new.items()}
        else:
            changes = {
                f: {"old": old.get(f), "new": v}
                for f, v in new.items()
                if old.get(f) != v
            }
        if changes:
            get_audit_log_model().objects.create(
                content_type=ContentType.objects.get_for_model(self),
                object_id=self.pk,
                action=Action.CREATE if is_new else Action.UPDATE,
                changes=changes,
                user=get_current_user(),
            )

    def delete(self, *args, **kwargs):
        get_audit_log_model().objects.create(
            content_type=ContentType.objects.get_for_model(self),
            object_id=self.pk,
            action=Action.DELETE,
            changes={},
            user=get_current_user(),
        )
        super().delete(*args, **kwargs)


class BaseTimestampModel(models.Model):
    """Inherit this model to add timestamps to your models"""

    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True, editable=False)

    class Meta:
        abstract = True
        ordering = ("updated_at",)


class UUIDBaseTimestampModel(BaseTimestampModel):
    """Inherit this model to have a uuid pk and timestamps"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class AuditableBaseTimestampModel(AuditLogMixin, BaseTimestampModel):
    """`BaseTimestampModel` with automatic audit logging of every save/delete"""

    class Meta:
        abstract = True
        ordering = ("updated_at",)


class AuditableUUIDBaseTimestampModel(AuditLogMixin, UUIDBaseTimestampModel):
    """`UUIDBaseTimestampModel` with automatic audit logging of every save/delete"""

    class Meta:
        abstract = True
