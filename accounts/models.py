from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models

phone_validator = RegexValidator(r"^\+?\d{10,15}$", "Enter a valid phone number (10-15 digits).")


class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=16, blank=True, validators=[phone_validator])

    def __str__(self):
        return self.email
