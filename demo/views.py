from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.contenttypes.models import ContentType
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from djangondor import bulk
from djangondor.models import get_audit_log_model

from .forms import ArticleForm, BookForm
from .models import Article, Book


class ArticleListView(LoginRequiredMixin, ListView):
    model = Article

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = Article.Status.choices
        return context


@login_required
@require_POST
def bulk_create_articles(request):
    count = int(request.POST.get("count", 3))
    objs = [Article(title=f"Bulk article {i + 1}") for i in range(count)]
    bulk.bulk_create(Article, objs)
    messages.success(request, f"Bulk-created {count} articles (via djangondor.bulk.bulk_create).")
    return redirect("demo:article-list")


@login_required
@require_POST
def bulk_create_articles_plain(request):
    # Standard Django, used exactly like Article.objects.bulk_create(objs) would be
    # anywhere else in the codebase — no audit rows are written for these.
    count = int(request.POST.get("count", 3))
    objs = [Article(title=f"Plain bulk article {i + 1}") for i in range(count)]
    Article.objects.bulk_create(objs)
    messages.warning(
        request,
        f"Bulk-created {count} articles via plain QuerySet.bulk_create — NOT audited, no AuditLog rows written.",
    )
    return redirect("demo:article-list")


@login_required
@require_POST
def bulk_update_articles(request):
    pks = request.POST.getlist("selected")
    status = request.POST.get("bulk_status")
    if pks and status:
        objs = [Article(pk=pk, status=status) for pk in pks]
        bulk.bulk_update(objs, ["status"])
        messages.success(request, f"Bulk-updated {len(objs)} articles (via djangondor.bulk.bulk_update).")
    else:
        messages.warning(request, "Select at least one article and a status first.")
    return redirect("demo:article-list")


class ArticleCreateView(LoginRequiredMixin, CreateView):
    model = Article
    form_class = ArticleForm
    success_url = reverse_lazy("demo:article-list")


class ArticleUpdateView(LoginRequiredMixin, UpdateView):
    model = Article
    form_class = ArticleForm
    success_url = reverse_lazy("demo:article-list")


class ArticleDeleteView(LoginRequiredMixin, DeleteView):
    model = Article
    success_url = reverse_lazy("demo:article-list")


class ArticleHistoryView(LoginRequiredMixin, DetailView):
    model = Article
    template_name = "demo/article_history.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["logs"] = get_audit_log_model().objects.filter(
            content_type=ContentType.objects.get_for_model(Article),
            object_id=self.object.pk,
        )
        return context


class BookListView(LoginRequiredMixin, ListView):
    model = Book


class BookCreateView(LoginRequiredMixin, CreateView):
    model = Book
    form_class = BookForm
    success_url = reverse_lazy("demo:book-list")


class BookUpdateView(LoginRequiredMixin, UpdateView):
    model = Book
    form_class = BookForm
    success_url = reverse_lazy("demo:book-list")


class BookDeleteView(LoginRequiredMixin, DeleteView):
    model = Book
    success_url = reverse_lazy("demo:book-list")


class BookHistoryView(LoginRequiredMixin, DetailView):
    model = Book
    template_name = "demo/book_history.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["logs"] = get_audit_log_model().objects.filter(
            content_type=ContentType.objects.get_for_model(Book),
            object_id=self.object.pk,
        )
        return context


@login_required
def api_demo(request):
    return render(request, "demo/api_demo.html")
