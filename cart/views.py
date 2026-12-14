from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product

from .models import Cart, CartItem
from .serializers import CartSerializer


def get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def cart_response(request, code=status.HTTP_200_OK):
    cart = get_cart(request.user)
    return Response(CartSerializer(cart, context={"request": request}).data, status=code)


def parse_quantity(value, default=1):
    try:
        qty = int(value if value is not None else default)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a number.")
    if qty < 1:
        raise ValueError("Quantity must be at least 1.")
    return qty


class CartView(APIView):
    """GET /api/cart/"""

    def get(self, request):
        return cart_response(request)


class CartAddView(APIView):
    """POST /api/cart/items/  {product_id, quantity}"""

    def post(self, request):
        product = get_object_or_404(Product, id=request.data.get("product_id"), is_active=True)
        try:
            qty = parse_quantity(request.data.get("quantity"))
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)
        cart = get_cart(request.user)
        item, _ = CartItem.objects.get_or_create(cart=cart, product=product, defaults={"quantity": 0})
        new_qty = item.quantity + qty
        if new_qty > product.stock:
            if item.quantity == 0:
                item.delete()
            return Response({"detail": f"Only {product.stock} unit(s) of {product.name} in stock."}, status=400)
        item.quantity = new_qty
        item.save()
        return cart_response(request, status.HTTP_201_CREATED)


class CartItemDetailView(APIView):
    """PATCH /api/cart/items/<id>/ {quantity}   DELETE /api/cart/items/<id>/"""

    def get_item(self, request, pk):
        return get_object_or_404(CartItem, pk=pk, cart__user=request.user)

    def patch(self, request, pk):
        item = self.get_item(request, pk)
        try:
            qty = parse_quantity(request.data.get("quantity"))
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)
        if qty > item.product.stock:
            return Response({"detail": f"Only {item.product.stock} unit(s) in stock."}, status=400)
        item.quantity = qty
        item.save()
        return cart_response(request)

    def delete(self, request, pk):
        self.get_item(request, pk).delete()
        return cart_response(request)


class CartClearView(APIView):
    def delete(self, request):
        get_cart(request.user).items.all().delete()
        return cart_response(request)
