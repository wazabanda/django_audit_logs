from django.db import models
from django.urls import reverse

from djangondor.models import AuditableBaseTimestampModel, AuditableUUIDBaseTimestampModel,BaseTimestampModel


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
    
    