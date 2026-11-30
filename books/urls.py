from django.urls import path

from . import views


urlpatterns = [
    path("", views.BookListView.as_view(), name="book-list"),
    path("books/add/", views.BookCreateView.as_view(), name="book-create"),
    path("books/<int:pk>/edit/", views.BookUpdateView.as_view(), name="book-update"),
    path(
        "books/<int:pk>/delete/",
        views.BookDeleteView.as_view(),
        name="book-delete",
    ),
    path("accounts/signup/", views.SignUpView.as_view(), name="signup"),
    path("api/summary/", views.book_summary, name="book-summary"),
]
