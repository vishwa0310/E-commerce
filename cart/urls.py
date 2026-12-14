from django.urls import path

from .views import CartAddView, CartClearView, CartItemDetailView, CartView

urlpatterns = [
    path("", CartView.as_view()),
    path("items/", CartAddView.as_view()),
    path("items/<int:pk>/", CartItemDetailView.as_view()),
    path("clear/", CartClearView.as_view()),
]
