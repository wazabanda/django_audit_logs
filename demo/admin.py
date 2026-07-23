from django.contrib import admin
from demo.models import Article, Author, Book, CustomAuditLog, TestModel
# Register your models here.


admin.site.register(Article)
admin.site.register(Author)
admin.site.register(Book)
admin.site.register(TestModel)


@admin.register(CustomAuditLog)
class CustomAuditLogAdmin(admin.ModelAdmin):
    list_display = ("action", "content_type", "object_id", "user", "source", "client_ip", "created_at")
    list_filter = ("action", "content_type")
    readonly_fields = [f.name for f in CustomAuditLog._meta.fields]