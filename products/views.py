from decimal import Decimal, InvalidOperation

from rest_framework import filters, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import SAFE_METHODS, AllowAny, IsAdminUser

from .models import Product, Tag
from .serializers import ProductSerializer, TagSerializer


class ProductPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 50


class ProductViewSet(viewsets.ModelViewSet):
    """
    GET  /api/products/?search=&category=&min_price=&max_price=&in_stock=true&ordering=price&page=1
    POST/PUT/PATCH/DELETE -> admin only (stock management = update 'stock' field)
    """
    serializer_class = ProductSerializer
    pagination_class = ProductPagination
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "description", "category__name", "tags__name"]
    ordering_fields = ["price", "created_at", "name"]

    def get_permissions(self):
        return [AllowAny()] if self.request.method in SAFE_METHODS else [IsAdminUser()]

    def get_queryset(self):
        qs = Product.objects.select_related("category").prefetch_related("tags")
        if not self.request.user.is_staff:
            qs = qs.filter(is_active=True)
        q = self.request.query_params
        cat = q.get("category")
        if cat:
            qs = qs.filter(category_id=cat) if cat.isdigit() else qs.filter(category__slug=cat)
        try:
            if q.get("min_price"):
                qs = qs.filter(price__gte=Decimal(q["min_price"]))
            if q.get("max_price"):
                qs = qs.filter(price__lte=Decimal(q["max_price"]))
        except InvalidOperation:
            pass
        if q.get("in_stock") == "true":
            qs = qs.filter(stock__gt=0)
        return qs.distinct()


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer

    def get_permissions(self):
        return [AllowAny()] if self.request.method in SAFE_METHODS else [IsAdminUser()]
