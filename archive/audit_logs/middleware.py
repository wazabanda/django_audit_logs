import contextvars
from contextlib import contextmanager
from types import SimpleNamespace

# contextvars over threading.local — correct under async views too.
_current_request = contextvars.ContextVar("current_request", default=None)


class CurrentUserMiddleware:
    """Stash the in-flight request so model-layer code (AuditLogMixin) can read who is
    making a change without every save() call threading a user through explicitly.
    Must sit after AuthenticationMiddleware in settings.MIDDLEWARE.

    Stores the *request*, not request.user, and get_current_user() reads request.user
    fresh each call rather than snapshotting it up front — matters for DRF (and
    anything else authenticating inside the view): TokenAuthentication/JWT/etc. run in
    perform_authentication(), which happens inside dispatch(), i.e. after this
    middleware has already stashed the request. Snapshotting request.user before that
    point would only ever see the session-based value.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = _current_request.set(request)
        try:
            return self.get_response(request)
        finally:
            _current_request.reset(token)


def get_current_request():
    """Returns the in-flight request, or `None` if there isn't one. Useful for a
    custom `AUDIT_LOG_MODEL` field that needs per-request context (e.g. client IP)
    via a field `default=` callable."""
    return _current_request.get()


def get_current_view_source():
    """Human-readable label for the view/viewset handling the in-flight request —
    e.g. "ArticleViewSet.partial_update" for a DRF viewset action, "ArticleCreateView"
    for a plain CBV, or a bare function name for an FBV. `None` outside a request or
    before URL resolution. Reads `request.resolver_match` (already populated by
    Django/DRF), no per-view instrumentation needed."""
    request = get_current_request()
    match = getattr(request, "resolver_match", None)
    if match is None:
        return None
    view = match.func
    cls = getattr(view, "cls", None) or getattr(view, "view_class", None)
    if cls is None:
        return view.__name__
    action = getattr(view, "actions", {}).get(getattr(request, "method", "").lower())
    return f"{cls.__name__}.{action}" if action else cls.__name__


def get_current_user():
    user = getattr(_current_request.get(), "user", None)
    return user if getattr(user, "is_authenticated", False) else None


@contextmanager
def run_as(user):
    """Attribute audit log entries to `user` outside of a request (management
    commands, shell, background tasks)::

        from audit_logs.middleware import run_as

        with run_as(some_user):
            Article.objects.create(...)
    """
    token = _current_request.set(SimpleNamespace(user=user))
    try:
        yield
    finally:
        _current_request.reset(token)
