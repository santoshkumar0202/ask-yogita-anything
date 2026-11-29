from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.text import slugify


class Profile(models.Model):
    """
    Public identity of a user. Auth is handled by Django's User model;
    Profile is what visitors see at /u/<slug>.
    """
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="profile"
    )
    slug = models.SlugField(max_length=40, unique=True)
    display_name = models.CharField(max_length=60)
    bio = models.TextField(max_length=280, blank=True)
    allow_messages = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.display_name} (@{self.slug})"


@receiver(post_save, sender=User)
def create_profile_for_new_user(sender, instance, created, **kwargs):
    """
    Whenever a new User is created (signup, createsuperuser, shell),
    automatically create the matching Profile.
    """
    if created:
        base = slugify(instance.username) or "user"
        slug = base
        # If two usernames slugify to the same value, append the user id
        if Profile.objects.filter(slug=slug).exists():
            slug = f"{base}-{instance.id}"

        Profile.objects.create(
            user=instance,
            slug=slug,
            display_name=instance.username,
        )