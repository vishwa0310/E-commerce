from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from addresses.models import Address
from cart.models import Cart
from payments.models import Payment
from payments.views import razorpay_client
from products.models import Product

from .models import Order, OrderItem
from .serializers import CreateOrderSerializer, OrderSerializer, OrderStatusSerializer


def base_qs():
    return Order.objects.select_related("user").prefetch_related("items", "payments")


class OrderListCreateView(APIView):
    """
    GET  /api/orders/  (my orders)
    POST /api/orders/  {address_id}                       -> whole cart becomes an order
    POST /api/orders/  {address_id, product_id, quantity} -> "Buy now": only that product (cart untouched)
    """

    def get(self, request):
        orders = base_qs().filter(user=request.user)
        return Response(OrderSerializer(orders, many=True).data)

    @transaction.atomic
    def post(self, request):
        ser = CreateOrderSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        address = get_object_or_404(Address, id=data["address_id"], user=request.user)

        direct_id = data.get("product_id")
        cart = None
        if direct_id:
            lines = [(direct_id, data["quantity"])]
        else:
            cart = Cart.objects.filter(user=request.user).first()
            cart_items = list(cart.items.all()) if cart else []
            if not cart_items:
                raise ValidationError({"detail": "Your cart is empty."})
            lines = [(i.product_id, i.quantity) for i in cart_items]

        # Lock the product rows so two buyers cannot buy the last item together
        products = Product.objects.select_for_update().in_bulk([pid for pid, _ in lines])

        order = Order.objects.create(
            user=request.user, address=address, shipping_address=address.as_text(), total=0
        )
        total = 0
        for pid, qty in lines:
            product = products.get(pid)
            if product is None:
                raise ValidationError({"detail": "Product not found."})
            if not product.is_active or product.stock < qty:
                raise ValidationError({"detail": f"'{product.name}' is out of stock (available: {product.stock})."})
            product.stock -= qty
            product.save(update_fields=["stock"])
            OrderItem.objects.create(
                order=order, product=product, product_name=product.name,
                price=product.price, quantity=qty,
            )
            total += product.price * qty
        order.total = total
        order.save(update_fields=["total"])
        if cart is not None:
            cart.items.all().delete()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return base_qs().filter(user=self.request.user)


class OrderCancelView(APIView):
    """POST /api/orders/<id>/cancel/  (PENDING, COD or PAID order) -> stock goes back; PAID -> refund"""
    CANCELLABLE = (Order.Status.PENDING, Order.Status.COD, Order.Status.PAID)

    @transaction.atomic
    def post(self, request, pk):
        order = get_object_or_404(Order.objects.select_for_update(), pk=pk, user=request.user)
        if order.status not in self.CANCELLABLE:
            return Response({"detail": "This order can no longer be cancelled."}, status=400)

        if order.status == Order.Status.PAID:
            payment = order.payments.filter(status=Payment.Status.SUCCESS).order_by("-id").first()
            if payment and not payment.razorpay_payment_id.startswith("demo_"):
                try:  # real Razorpay refund (test mode = fake money)
                    razorpay_client().payment.refund(
                        payment.razorpay_payment_id, {"amount": int(payment.amount * 100)}
                    )
                except Exception:
                    return Response({"detail": "Refund failed. Please try again later."}, status=502)
            if payment:
                payment.status = Payment.Status.REFUNDED
                payment.save(update_fields=["status", "updated_at"])

        for item in order.items.select_related("product"):
            if item.product:
                item.product.stock += item.quantity
                item.product.save(update_fields=["stock"])
        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status"])
        return Response(OrderSerializer(order).data)


class OrderCODView(APIView):
    """POST /api/orders/<id>/cod/  -> confirm the order as Cash on Delivery"""

    @transaction.atomic
    def post(self, request, pk):
        order = get_object_or_404(Order.objects.select_for_update(), pk=pk, user=request.user)
        if order.status != Order.Status.PENDING:
            return Response({"detail": "This order cannot be changed."}, status=400)
        order.status = Order.Status.COD
        order.save(update_fields=["status"])
        return Response(OrderSerializer(order).data)


class AdminOrderListView(generics.ListAPIView):
    """GET /api/orders/admin/all/ (admin)"""
    permission_classes = [IsAdminUser]
    serializer_class = OrderSerializer

    def get_queryset(self):
        qs = base_qs()
        s = self.request.query_params.get("status")
        return qs.filter(status=s) if s else qs


class AdminOrderStatusView(APIView):
    """PATCH /api/orders/<id>/status/ {status} (admin)"""
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        ser = OrderStatusSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        order.status = ser.validated_data["status"]
        order.save(update_fields=["status"])
        return Response(OrderSerializer(order).data)