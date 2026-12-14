from rest_framework.routers import DefaultRouter

from .views import ProductViewSet, TagViewSet

router = DefaultRouter()
router.register("tags", TagViewSet, basename="tag")
router.register("", ProductViewSet, basename="product")
urlpatterns = router.urls
