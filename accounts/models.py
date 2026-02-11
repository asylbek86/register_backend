from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Custom user model that adds a unique phone number field.
    """

    phone = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Номер телефона",
    )

    def __str__(self) -> str:  # pragma: no cover - simple representation
        full_name = self.get_full_name() or self.username
        return f"{self.phone} - {full_name}"

