# from django.db import models

# from orders.models import Order


# class Payment(models.Model):
#     class Status(models.TextChoices):
#         CREATED = "CREATED", "Created"
#         SUCCESS = "SUCCESS", "Success"
#         FAILED = "FAILED", "Failed"
#         REFUNDED = "REFUNDED", "Refunded"

#     order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
#     razorpay_order_id = models.CharField(max_length=100, unique=True)
#     razorpay_payment_id = models.CharField(max_length=100, blank=True)
#     razorpay_signature = models.CharField(max_length=255, blank=True)
#     amount = models.DecimalField(max_digits=12, decimal_places=2)
#     currency = models.CharField(max_length=3, default="INR")
#     status = models.CharField(max_length=10, choices=Status.choices, default=Status.CREATED)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"{self.razorpay_order_id} - {self.status}"






# from django.db import models

# from orders.models import Order


# class Payment(models.Model):
#     class Status(models.TextChoices):
#         CREATED = "CREATED", "Created"
#         SUCCESS = "SUCCESS", "Success"
#         FAILED = "FAILED", "Failed"
#         REFUNDED = "REFUNDED", "Refunded"

#     order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
#     razorpay_order_id = models.CharField(max_length=100, unique=True)
#     razorpay_payment_id = models.CharField(max_length=100, blank=True)
#     razorpay_signature = models.CharField(max_length=255, blank=True)
#     amount = models.DecimalField(max_digits=12, decimal_places=2)
#     currency = models.CharField(max_length=3, default="INR")
#     status = models.CharField(max_length=10, choices=Status.choices, default=Status.CREATED)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"{self.razorpay_order_id} - {self.status}"


# class PaymentQR(models.Model):
#     """QR code photo of the shop owner for GPay / PhonePe / Paytm (uploaded in Django admin)."""

#     class Method(models.TextChoices):
#         GPAY = "gpay", "GPay"
#         PHONEPE = "phonepe", "PhonePe"
#         PAYTM = "paytm", "Paytm"

#     method = models.CharField(max_length=10, choices=Method.choices, unique=True)
#     image = models.ImageField(upload_to="payment_qr/")
#     upi_id = models.CharField(max_length=100, blank=True, help_text="Shown under the QR. Example: vishwa@okhdfcbank")
#     is_active = models.BooleanField(default=True)

#     class Meta:
#         verbose_name = "Payment QR code"
#         verbose_name_plural = "Payment QR codes"

#     def __str__(self):
#         return self.get_method_display()





from django.db import models

from orders.models import Order


class Payment(models.Model):
    class Status(models.TextChoices):
        CREATED = "CREATED", "Created"
        SUCCESS = "SUCCESS", "Success"
        FAILED = "FAILED", "Failed"
        REFUNDED = "REFUNDED", "Refunded"

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
    razorpay_order_id = models.CharField(max_length=100, unique=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True)
    razorpay_signature = models.CharField(max_length=255, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="INR")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.CREATED)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.razorpay_order_id} - {self.status}"


class PaymentQR(models.Model):
    """QR code photo of the shop owner for GPay / PhonePe / Paytm (uploaded in Django admin)."""

    class Method(models.TextChoices):
        GPAY = "gpay", "GPay"
        PHONEPE = "phonepe", "PhonePe"
        PAYTM = "paytm", "Paytm"

    method = models.CharField(max_length=10, choices=Method.choices, unique=True)
    image = models.ImageField(upload_to="payment_qr/")
    upi_id = models.CharField(max_length=100, blank=True, help_text="Shown under the QR. Example: vishwa@okhdfcbank")
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Payment QR code"
        verbose_name_plural = "Payment QR codes"

    def __str__(self):
        return self.get_method_display()