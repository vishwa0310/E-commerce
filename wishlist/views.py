from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product

from .models import WishlistItem
from .serializers import WishlistItemSerializer


class WishlistView(APIView):
    """GET /api/wishlist/    POST /api/wishlist/ {product_id}"""

    def get(self, request):
        items = WishlistItem.objects.filter(user=request.user).select_related("product")
        return Response(WishlistItemSerializer(items, many=True, context={"request": request}).data)

    def post(self, request):
        product = get_object_or_404(Product, id=request.data.get("product_id"), is_active=True)
        item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
        data = WishlistItemSerializer(item, context={"request": request}).data
        return Response(data, status=201 if created else 200)


class WishlistRemoveView(APIView):
    """DELETE /api/wishlist/<product_id>/"""

    def delete(self, request, product_id):
        deleted, _ = WishlistItem.objects.filter(user=request.user, product_id=product_id).delete()
        if not deleted:
            return Response({"detail": "Not in wishlist."}, status=404)
        return Response(status=204)
