from rest_framework.viewsets import ModelViewSet

from .models import Article
from .serializers import ArticleSerializer


class ArticleViewSet(ModelViewSet):
    """Plain DRF CRUD for Article. Exists to exercise AuditLogMixin through DRF's
    TokenAuthentication, which authenticates inside dispatch() rather than in
    middleware — see djangondor.middleware.CurrentUserMiddleware's docstring."""

    queryset = Article.objects.all()
    serializer_class = ArticleSerializer
