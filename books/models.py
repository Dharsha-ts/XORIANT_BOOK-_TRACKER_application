from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator
from django.db import models


def validate_title(value):
    if not value or not value.strip():
        raise ValidationError("Enter a book title.")


class Book(models.Model):
    class ReadingStatus(models.TextChoices):
        WANT_TO_READ = "want_to_read", "Want to read"
        READING = "reading", "Currently reading"
        READ = "read", "Finished"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="books",
    )
    title = models.CharField(
        max_length=200,
        validators=[validate_title, MaxLengthValidator(200)],
    )
    author = models.CharField(max_length=150)
    notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=ReadingStatus.choices,
        default=ReadingStatus.WANT_TO_READ,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "title"]

    def __str__(self):
        return f"{self.title} by {self.author}"
