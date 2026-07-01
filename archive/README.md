# archive/audit_logs

The original standalone `AuditLogMixin` implementation, before this project
switched to the equivalent feature in [djangondor](../../djangondor)
(`AuditableBaseTimestampModel` / `AuditableUUIDBaseTimestampModel`).

Includes `bulk.py` — audited `bulk_create`/`bulk_update` wrappers, since
`AuditLogMixin` only hooks `save()`/`delete()` and plain `QuerySet.bulk_create`/
`bulk_update` bypass both silently.

Not in `INSTALLED_APPS` — inert, kept for reference only. To resurrect it,
copy `audit_logs/` back to the project root, add `"audit_logs"` to
`INSTALLED_APPS`, and `"audit_logs.middleware.CurrentUserMiddleware"` to
`MIDDLEWARE` (see the demo project's `config/settings.py` history for
exact placement).
