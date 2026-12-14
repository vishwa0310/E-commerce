# from django.conf import settings
# from django.db import models

# from addresses.models import Address
# from products.models import Product


# class Order(models.Model):
#     class Status(models.TextChoices):
#         PENDING = "PENDING", "Pending payment"
#         PAID = "PAID", "Paid"
#         SHIPPED = "SHIPPED", "Shipped"
#         DELIVERED = "DELIVERED", "Delivered"
#         CANCELLED = "CANCELLED", "Cancelled"

#     user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
#     address = models.ForeignKey(Address, null=True, on_delete=models.SET_NULL)
#     shipping_address = models.TextField()  # snapshot: stays correct even if the address is edited/deleted
#     total = models.DecimalField(max_digits=12, decimal_places=2)
#     status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["-created_at"]

#     def __str__(self):
#         return f"Order #{self.pk} - {self.status}"


# class OrderItem(models.Model):
#     order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
#     product = models.ForeignKey(Product, null=True, on_delete=models.SET_NULL)
#     product_name = models.CharField(max_length=200)  # snapshot
#     price = models.DecimalField(max_digits=10, decimal_places=2)  # snapshot
#     quantity = models.PositiveIntegerField()

#     @property
#     def subtotal(self):
#         return self.price * self.quantity


from django.conf import settings
from django.db import models

from addresses.models import Address
from products.models import Product


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending payment"
        COD = "COD", "Cash on delivery"
        PAID = "PAID", "Paid"
        SHIPPED = "SHIPPED", "Shipped"
        DELIVERED = "DELIVERED", "Delivered"
        CANCELLED = "CANCELLED", "Cancelled"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    address = models.ForeignKey(Address, null=True, on_delete=models.SET_NULL)
    shipping_address = models.TextField()  # snapshot: stays correct even if the address is edited/deleted
    total = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk} - {self.status}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, null=True, on_delete=models.SET_NULL)
    product_name = models.CharField(max_length=200)  # snapshot
    price = models.DecimalField(max_digits=10, decimal_places=2)  # snapshot
    quantity = models.PositiveIntegerField()

    @property
    def subtotal(self):
        return self.price * self.quantity