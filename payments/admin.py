# from django.contrib import admin

# from .models import Payment


# @admin.register(Payment)
# class PaymentAdmin(admin.ModelAdmin):
#     list_display = ("razorpay_order_id", "order", "amount", "status", "created_at")
#     list_filter = ("status",)

from django.contrib import admin

from .models import Payment, PaymentQR


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("razorpay_order_id", "order", "amount", "status", "created_at")
    list_filter = ("status",)


@admin.register(PaymentQR)
class PaymentQRAdmin(admin.ModelAdmin):
    list_display = ("method", "upi_id", "is_active")