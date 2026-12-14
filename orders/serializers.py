from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_name", "price", "quantity", "subtotal"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)
    payment_status = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ["id", "user_email", "shipping_address", "total", "status", "payment_status", "created_at", "items"]

    def get_payment_status(self, obj):
        p = obj.payments.order_by("-id").first()
        return p.status if p else None


class CreateOrderSerializer(serializers.Serializer):
    address_id = serializers.IntegerField()
    # Optional "Buy now": order just this one product (cart is not touched)
    product_id = serializers.IntegerField(required=False)
    quantity = serializers.IntegerField(required=False, min_value=1, max_value=100, default=1)


class OrderStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.Status.choices)