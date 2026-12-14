from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order
from orders.serializers import OrderSerializer
from products.models import Product


class DashboardStatsView(APIView):
    """GET /api/dashboard/stats/ (admin only)"""
    permission_classes = [IsAdminUser]

    def get(self, request):
        earned = [Order.Status.PAID, Order.Status.SHIPPED, Order.Status.DELIVERED]
        revenue = Order.objects.filter(status__in=earned).aggregate(t=Sum("total"))["t"] or 0
        by_status = {r["status"]: r["c"] for r in Order.objects.values("status").annotate(c=Count("id"))}
        low_stock = Product.objects.filter(stock__lte=5).values("id", "name", "stock")[:10]
        recent = Order.objects.select_related("user").prefetch_related("items", "payments")[:5]
        return Response({
            "users": get_user_model().objects.count(),
            "products": Product.objects.count(),
            "orders": Order.objects.count(),
            "revenue": revenue,
            "orders_by_status": by_status,
            "low_stock": list(low_stock),
            "recent_orders": OrderSerializer(recent, many=True).data,
        })
