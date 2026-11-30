from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import Book


class BookTrackerTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(
            username="reader", password="test-password-123"
        )
        self.other_user = get_user_model().objects.create_user(
            username="someone-else", password="test-password-123"
        )
        self.book = Book.objects.create(
            owner=self.owner, title="Dune", author="Frank Herbert"
        )
        self.client.force_login(self.owner)
        cache.clear()

    def test_book_list_and_summary_are_user_specific(self):
        Book.objects.create(
            owner=self.other_user, title="Hidden book", author="Another author"
        )

        response = self.client.get(reverse("book-list"))
        self.assertContains(response, "Dune")
        self.assertNotContains(response, "Hidden book")

        summary = self.client.get(reverse("book-summary"))
        self.assertEqual(
            summary.json(),
            {"total": 1, "want_to_read": 1, "reading": 0, "read": 0},
        )

    def test_other_user_cannot_edit_or_delete_book(self):
        self.client.force_login(self.other_user)

        edit_response = self.client.get(
            reverse("book-update", kwargs={"pk": self.book.pk})
        )
        delete_response = self.client.get(
            reverse("book-delete", kwargs={"pk": self.book.pk})
        )

        self.assertEqual(edit_response.status_code, 404)
        self.assertEqual(delete_response.status_code, 404)
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_summary_cache_refreshes_after_book_update(self):
        url = reverse("book-summary")
        self.assertEqual(self.client.get(url).json()["want_to_read"], 1)

        response = self.client.post(
            reverse("book-update", kwargs={"pk": self.book.pk}),
            {
                "title": "Dune",
                "author": "Frank Herbert",
                "notes": "",
                "status": Book.ReadingStatus.READING,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get(url).json()["reading"], 1)

    def test_blank_title_is_rejected(self):
        response = self.client.post(
            reverse("book-create"),
            {"title": "   ", "author": "Author", "status": "want_to_read"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Book.objects.filter(owner=self.owner).exclude(pk=self.book.pk).exists())
        self.assertContains(response, "Enter a book title.")
