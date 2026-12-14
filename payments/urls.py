# from django.urls import path

# from .views import CreatePaymentView, FailedPaymentView, PaymentStatusView, VerifyPaymentView

# urlpatterns = [
#     path("create/", CreatePaymentView.as_view()),
#     path("verify/", VerifyPaymentView.as_view()),
#     path("failed/", FailedPaymentView.as_view()),
#     path("status/<int:order_id>/", PaymentStatusView.as_view()),
# ]

# from django.urls import path

# from .views import (CreatePaymentView, DemoPaymentView, FailedPaymentView,
#                     PaymentStatusView, VerifyPaymentView)

# urlpatterns = [
#     path("create/", CreatePaymentView.as_view()),
#     path("demo/", DemoPaymentView.as_view()),
#     path("verify/", VerifyPaymentView.as_view()),
#     path("failed/", FailedPaymentView.as_view()),
#     path("status/<int:order_id>/", PaymentStatusView.as_view()),
# ]







from django.urls import path

from .views import (CreatePaymentView, DemoPaymentView, FailedPaymentView,
                    PaymentQRView, PaymentStatusView, VerifyPaymentView)

urlpatterns = [
    path("create/", CreatePaymentView.as_view()),
    path("demo/", DemoPaymentView.as_view()),
    path("qr/", PaymentQRView.as_view()),
    path("verify/", VerifyPaymentView.as_view()),
    path("failed/", FailedPaymentView.as_view()),
    path("status/<int:order_id>/", PaymentStatusView.as_view()),
]