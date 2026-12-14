from django.urls import path

from .views import WishlistRemoveView, WishlistView

urlpatterns = [
    path("", WishlistView.as_view()),
    path("<int:product_id>/", WishlistRemoveView.as_view()),
]
