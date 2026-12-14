from django.urls import path

from .views import (AdminOrderListView, AdminOrderStatusView, OrderCancelView, OrderCODView,
                    OrderDetailView, OrderListCreateView)

urlpatterns = [
    path("", OrderListCreateView.as_view()),
    path("admin/all/", AdminOrderListView.as_view()),
    path("<int:pk>/", OrderDetailView.as_view()),
    path("<int:pk>/cancel/", OrderCancelView.as_view()),
    path("<int:pk>/cod/", OrderCODView.as_view()),
    path("<int:pk>/status/", AdminOrderStatusView.as_view()),
]