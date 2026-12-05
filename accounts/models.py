from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_ADMIN = "admin"
    ROLE_CLIENT = "client"
    ROLE_CHOICES = [(ROLE_ADMIN, "Administrateur"), (ROLE_CLIENT, "Client")]

    role = models.CharField("Rôle", max_length=10, choices=ROLE_CHOICES, default=ROLE_CLIENT)
    phone = models.CharField("Téléphone", max_length=20, blank=True)
    avatar = models.ImageField("Photo de profil", upload_to="avatars/", blank=True, null=True)

    @property
    def is_restaurant_admin(self):
        return self.role == self.ROLE_ADMIN

    @property
    def is_admin_manager(self):
        return self.is_superuser and self.username == "admintest"

    def save(self, *args, **kwargs):
        if self.is_superuser:          # un superuser (createsuperuser) est toujours admin
            self.role = self.ROLE_ADMIN
        super().save(*args, **kwargs)

    def __str__(self):
        return self.get_full_name() or self.username
