import contextvars

# contextvars over threading.local — correct under async views too.
_current_user = contextvars.ContextVar("current_user", default=None)


class CurrentUserMiddleware:
    """Stash the authenticated user so model-layer code (AuditLogMixin) can
    read it without every save() call threading a user through explicitly.
    Must sit after AuthenticationMiddleware in settings.MIDDLEWARE."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = _current_user.set(getattr(request, "user", None))
        try:
            return self.get_response(request)
        finally:
            _current_user.reset(token)


def get_current_user():
    user = _current_user.get()
    return user if getattr(user, "is_authenticated", False) else None
