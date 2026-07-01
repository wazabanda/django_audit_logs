from django import forms

from .models import Article, Book


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "body", "status"]


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["author", "title", "genre", "price", "published_date", "is_available"]
        widgets = {"published_date": forms.DateInput(attrs={"type": "date"})}
