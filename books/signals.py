import logging

from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Book

logger = logging.getLogger(__name__)


def invalidate_book_summary(owner_id):
    cache.delete(f"book-summary:{owner_id}")


@receiver(post_save, sender=Book)
def record_book_save(sender, instance, created, **kwargs):
    invalidate_book_summary(instance.owner_id)
    action = "created" if created else "updated"
    logger.info("Book %s: id=%s owner_id=%s", action, instance.pk, instance.owner_id)


@receiver(post_delete, sender=Book)
def record_book_delete(sender, instance, **kwargs):
    invalidate_book_summary(instance.owner_id)
    logger.info("Book deleted: id=%s owner_id=%s", instance.pk, instance.owner_id)
