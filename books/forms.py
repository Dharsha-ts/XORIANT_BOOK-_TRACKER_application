from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    title = forms.CharField(
        max_length=200,
        error_messages={"required": "Enter a book title."},
    )
    author = forms.CharField(
        max_length=150,
        error_messages={"required": "Enter the author's name."},
    )

    class Meta:
        model = Book
        fields = ["title", "author", "notes", "status"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Enter a book title.")
        return title

    def clean_author(self):
        author = self.cleaned_data["author"].strip()
        if not author:
            raise forms.ValidationError("Enter the author's name.")
        return author
