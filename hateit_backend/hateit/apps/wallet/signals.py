from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import Wallet


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_wallet(sender, instance, created, **kwargs):
    """Auto-create a ₹50 starter wallet for every new user."""
    if created:
        Wallet.objects.create(user=instance, balance=50)
