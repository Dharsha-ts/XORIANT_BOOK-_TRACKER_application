from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "owner", "status", "updated_at")
    list_filter = ("status", "created_at")
    search_fields = ("title", "author", "owner__username")
    readonly_fields = ("created_at", "updated_at")
