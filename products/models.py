# from decimal import Decimal

# from django.core.validators import MinValueValidator
# from django.db import models

# from categories.models import Category
# from config.utils import unique_slugify


# class Tag(models.Model):
#     name = models.CharField(max_length=50, unique=True)

#     def __str__(self):
#         return self.name


# class Product(models.Model):
#     category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
#     tags = models.ManyToManyField(Tag, blank=True, related_name="products")  # Many-to-Many
#     name = models.CharField(max_length=200)
#     slug = models.SlugField(max_length=220, unique=True, blank=True)
#     description = models.TextField(blank=True)
#     price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
#     stock = models.PositiveIntegerField(default=0)
#     image = models.ImageField(upload_to="products/", blank=True, null=True)
#     is_active = models.BooleanField(default=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["-created_at"]

#     @property
#     def in_stock(self):
#         return self.stock > 0

#     def save(self, *args, **kwargs):
#         if not self.slug:
#             self.slug = unique_slugify(self, self.name)
#         super().save(*args, **kwargs)

#     def __str__(self):
#         return self.name


from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from categories.models import Category
from config.utils import unique_slugify


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    tags = models.ManyToManyField(Tag, blank=True, related_name="products")
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    stock = models.PositiveIntegerField(default=0)
    # ---- per product details (each product has its own values) ----
    delivery_days = models.PositiveSmallIntegerField(
        default=4, validators=[MinValueValidator(1), MaxValueValidator(30)],
        help_text="Estimated delivery time in days (example: 3)",
    )
    warranty = models.CharField(max_length=100, blank=True, help_text="Example: 1 Year Manufacturer Warranty")
    highlights = models.TextField(blank=True, help_text="One highlight per line. Example: 16 GB RAM")
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def in_stock(self):
        return self.stock > 0

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    """Extra photos of one product (One-to-Many: one product, many images)."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/")
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return f"{self.product.name} - image {self.pk}"