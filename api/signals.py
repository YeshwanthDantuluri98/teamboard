import secrets
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

from .models import Company


@receiver(post_save, sender=User)
def create_company_profile(sender, instance, created, **kwargs):
    """
    Auto-create Company profile when a new User is created.
    API key is generated here, not in the view.
    """

    is_first_creation = created or getattr(instance._state, 'adding', False)

    if is_first_creation and not hasattr(instance, 'company'):
        Company.objects.create(
            user=instance,
            company_name=instance.email or instance.username,
            api_key=secrets.token_urlsafe(32)
        )