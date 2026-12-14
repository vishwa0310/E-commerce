from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models


class Address(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="addresses")
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=16, validators=[RegexValidator(r"^\+?\d{10,15}$", "Enter a valid phone number.")])
    line1 = models.CharField("Address line 1", max_length=200)
    line2 = models.CharField("Address line 2", max_length=200, blank=True)
    city = models.CharField(max_length=80)
    state = models.CharField(max_length=80)
    pincode = models.CharField(max_length=6, validators=[RegexValidator(r"^\d{6}$", "Pincode must be 6 digits.")])
    is_default = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "addresses"
        ordering = ["-is_default", "-id"]

    def as_text(self):
        parts = [self.full_name, self.line1, self.line2, f"{self.city}, {self.state} - {self.pincode}", f"Phone: {self.phone}"]
        return "\n".join(p for p in parts if p)

    def __str__(self):
        return f"{self.full_name} - {self.city}"
