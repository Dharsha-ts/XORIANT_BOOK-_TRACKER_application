from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.cache import cache
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import BookForm
from .models import Book


class BookListView(LoginRequiredMixin, ListView):
    model = Book
    template_name = "books/book_list.html"
    context_object_name = "books"

    def get_queryset(self):
        return Book.objects.filter(owner=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["book_counts"] = self.get_queryset().aggregate(
            total=Count("id"),
            want_to_read=Count(
                "id", filter=Q(status=Book.ReadingStatus.WANT_TO_READ)
            ),
            reading=Count("id", filter=Q(status=Book.ReadingStatus.READING)),
            read=Count("id", filter=Q(status=Book.ReadingStatus.READ)),
        )
        return context


class OwnedBookMixin(LoginRequiredMixin):
    model = Book
    form_class = BookForm
    template_name = "books/book_form.html"

    def get_queryset(self):
        return Book.objects.filter(owner=self.request.user)

    def form_invalid(self, form):
        messages.error(self.request, "Please fix the errors below.")
        return super().form_invalid(form)


class BookCreateView(OwnedBookMixin, CreateView):
    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, "Book added to your tracker.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("book-list")


class BookUpdateView(OwnedBookMixin, UpdateView):
    def form_valid(self, form):
        messages.success(self.request, "Book details updated.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("book-list")


class BookDeleteView(LoginRequiredMixin, DeleteView):
    model = Book
    template_name = "books/book_confirm_delete.html"
    success_url = reverse_lazy("book-list")

    def get_queryset(self):
        return Book.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Book removed from your tracker.")
        return super().form_valid(form)


class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("book-list")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Your account has been created.")
        return response


@login_required
def book_summary(request):
    cache_key = f"book-summary:{request.user.pk}"
    summary = cache.get(cache_key)
    if summary is None:
        counts = Book.objects.filter(owner=request.user).aggregate(
            total=Count("id"),
            want_to_read=Count(
                "id", filter=Q(status=Book.ReadingStatus.WANT_TO_READ)
            ),
            reading=Count("id", filter=Q(status=Book.ReadingStatus.READING)),
            read=Count("id", filter=Q(status=Book.ReadingStatus.READ)),
        )
        summary = {
            "total": counts["total"],
            "want_to_read": counts["want_to_read"],
            "reading": counts["reading"],
            "read": counts["read"],
        }
        cache.set(cache_key, summary, timeout=300)
    return JsonResponse(summary)
