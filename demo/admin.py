from django.contrib import admin
from demo.models import Article, Author, Book,TestModel
# Register your models here.


admin.site.register(Article)
admin.site.register(Author)
admin.site.register(Book)
admin.site.register(TestModel)