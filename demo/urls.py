from django.urls import path

from . import views

app_name = "demo"

urlpatterns = [
    path("", views.ArticleListView.as_view(), name="article-list"),
    path("new/", views.ArticleCreateView.as_view(), name="article-create"),
    path("<int:pk>/edit/", views.ArticleUpdateView.as_view(), name="article-update"),
    path("<int:pk>/delete/", views.ArticleDeleteView.as_view(), name="article-delete"),
    path("<int:pk>/history/", views.ArticleHistoryView.as_view(), name="article-history"),
    path("bulk/create/", views.bulk_create_articles, name="article-bulk-create"),
    path("bulk/create-plain/", views.bulk_create_articles_plain, name="article-bulk-create-plain"),
    path("bulk/update/", views.bulk_update_articles, name="article-bulk-update"),
    path("books/", views.BookListView.as_view(), name="book-list"),
    path("books/new/", views.BookCreateView.as_view(), name="book-create"),
    path("books/<uuid:pk>/edit/", views.BookUpdateView.as_view(), name="book-update"),
    path("books/<uuid:pk>/delete/", views.BookDeleteView.as_view(), name="book-delete"),
    path("books/<uuid:pk>/history/", views.BookHistoryView.as_view(), name="book-history"),
    path("api-demo/", views.api_demo, name="api-demo"),
]
