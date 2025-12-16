from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse


class User(AbstractUser):
    """
    Custom user model that extends Django's AbstractUser.
    Adds bio, avatar (stored in Firebase), and enforces unique username-based profile URLs.
    """
    username = models.CharField(
        max_length=50,
        unique=True,
        help_text='Required. 50 characters or fewer. Letters, digits and @/./+/-/_ only.',
    )
    bio = models.TextField(blank=True, default='')

    # Firebase Storage public URL for the user's avatar.
    # Empty string means the default placeholder avatar will be shown.
    avatar_url = models.URLField(blank=True, default='')

    # Firebase Storage path (used for deletion when avatar is replaced)
    avatar_firebase_path = models.CharField(max_length=500, blank=True, default='')

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.username

    def get_absolute_url(self):
        return reverse('profile', kwargs={'username': self.username})

    @property
    def display_avatar(self):
        """Return avatar URL, falling back to a static default placeholder."""
        return self.avatar_url or ''
