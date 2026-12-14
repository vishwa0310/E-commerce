# from django.contrib import admin

# from .models import Product, Tag


# @admin.register(Product)
# class ProductAdmin(admin.ModelAdmin):
#     list_display = ("name", "category", "price", "stock", "is_active")
#     list_filter = ("category", "is_active")
#     search_fields = ("name",)


# admin.site.register(Tag)


from django.contrib import admin

from .models import Product, ProductImage, Tag


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "stock", "delivery_days", "warranty", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name",)
    inlines = [ProductImageInline]


admin.site.register(Tag)