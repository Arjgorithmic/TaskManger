# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_SUPERADMIN = 'superadmin'
    ROLE_ADMIN = 'admin'
    ROLE_USER = 'user'
    ROLE_CHOICES = [
        (ROLE_SUPERADMIN, 'SuperAdmin'),
        (ROLE_ADMIN, 'Admin'),
        (ROLE_USER, 'User'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_USER)
    assigned_admin = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        limit_choices_to={'role': ROLE_ADMIN},
        related_name='managed_users'
    )

    def is_superadmin(self):
        return self.role == self.ROLE_SUPERADMIN

    def is_admin(self):
        return self.role == self.ROLE_ADMIN

    def is_user(self):
        return self.role == self.ROLE_USER

    def __str__(self):
        return f"{self.username} ({self.role})"
