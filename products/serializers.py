# from rest_framework import serializers

# from .models import Product, Tag


# class ProductSerializer(serializers.ModelSerializer):
#     category_name = serializers.CharField(source="category.name", read_only=True)
#     tags = serializers.StringRelatedField(many=True, read_only=True)
#     tag_ids = serializers.PrimaryKeyRelatedField(
#         queryset=Tag.objects.all(), many=True, write_only=True, required=False
#     )
#     in_stock = serializers.BooleanField(read_only=True)

#     class Meta:
#         model = Product
#         fields = [
#             "id", "category", "category_name", "name", "slug", "description", "price",
#             "stock", "image", "is_active", "in_stock", "tags", "tag_ids", "created_at",
#         ]
#         read_only_fields = ["slug", "created_at"]

#     def create(self, validated_data):
#         tags = validated_data.pop("tag_ids", [])
#         product = super().create(validated_data)
#         product.tags.set(tags)
#         return product

#     def update(self, instance, validated_data):
#         tags = validated_data.pop("tag_ids", None)
#         product = super().update(instance, validated_data)
#         if tags is not None:
#             product.tags.set(tags)
#         return product


# class ProductMiniSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Product
#         fields = ["id", "name", "price", "image", "stock"]


# class TagSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Tag
#         fields = ["id", "name"]





from rest_framework import serializers

from .models import Product, Tag


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    tags = serializers.StringRelatedField(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, write_only=True, required=False
    )
    in_stock = serializers.BooleanField(read_only=True)
    gallery = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id", "category", "category_name", "name", "slug", "description", "price",
            "stock", "delivery_days", "warranty", "highlights",
            "image", "gallery", "is_active", "in_stock", "tags", "tag_ids", "created_at",
        ]
        read_only_fields = ["slug", "created_at"]

    def get_gallery(self, obj):
        """Main image first, then the extra images."""
        urls = []
        if obj.image:
            urls.append(obj.image.url)
        urls += [i.image.url for i in obj.images.all()]
        request = self.context.get("request")
        return [request.build_absolute_uri(u) if request else u for u in urls]

    def create(self, validated_data):
        tags = validated_data.pop("tag_ids", [])
        product = super().create(validated_data)
        product.tags.set(tags)
        return product

    def update(self, instance, validated_data):
        tags = validated_data.pop("tag_ids", None)
        product = super().update(instance, validated_data)
        if tags is not None:
            product.tags.set(tags)
        return product


class ProductMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "price", "image", "stock"]


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]