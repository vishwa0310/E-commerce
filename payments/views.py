# import logging
# import uuid

# import razorpay
# from django.conf import settings
# from django.db import transaction
# from django.shortcuts import get_object_or_404
# from razorpay.errors import BadRequestError, SignatureVerificationError
# from rest_framework.response import Response
# from rest_framework.views import APIView

# from orders.models import Order

# from .models import Payment
# from .serializers import (CreatePaymentSerializer, FailedPaymentSerializer,
#                           PaymentSerializer, VerifyPaymentSerializer)

# logger = logging.getLogger(__name__)


# def razorpay_client():
#     return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


# def keys_configured():
#     """False if .env still has empty / placeholder (xxxx, PASTE_...) Razorpay keys."""
#     key_id = (settings.RAZORPAY_KEY_ID or "").strip()
#     secret = (settings.RAZORPAY_KEY_SECRET or "").strip()
#     if not key_id.startswith("rzp_") or not secret:
#         return False
#     bad = ("xxxx", "paste", "your_")
#     return not any(b in key_id.lower() or b in secret.lower() for b in bad)


# class CreatePaymentView(APIView):
#     """POST /api/payments/create/ {order_id} -> Razorpay order details for checkout.js"""

#     def post(self, request):
#         ser = CreatePaymentSerializer(data=request.data)
#         ser.is_valid(raise_exception=True)
#         order = get_object_or_404(Order, id=ser.validated_data["order_id"], user=request.user)
#         if order.status != Order.Status.PENDING:
#             return Response({"detail": "This order is not waiting for payment."}, status=400)

#         amount_paise = int(order.total * 100)  # Razorpay needs the smallest unit (paise)

#         if not keys_configured():
#             if settings.DEBUG:
#                 # No real Razorpay keys yet: tell the browser to show the DEMO payment screen
#                 return Response({"demo": True, "order_id": order.id, "amount": amount_paise, "currency": "INR"})
#             return Response(
#                 {"detail": "Razorpay keys are not set correctly in the .env file."}, status=500
#             )

#         try:
#             rp_order = razorpay_client().order.create(
#                 {"amount": amount_paise, "currency": "INR", "receipt": f"order_{order.id}"}
#             )
#         except BadRequestError as e:
#             logger.exception("Razorpay rejected the request")
#             msg = "Razorpay rejected the keys (Authentication failed). Check Key Id and Secret in .env."
#             if settings.DEBUG:
#                 msg = f"Razorpay error: {e}"
#             return Response({"detail": msg}, status=502)
#         except Exception as e:
#             logger.exception("Razorpay order creation failed")
#             msg = "Could not reach payment gateway. Try again."
#             if settings.DEBUG:
#                 msg = f"Razorpay error: {e}"
#             return Response({"detail": msg}, status=502)

#         Payment.objects.create(order=order, razorpay_order_id=rp_order["id"], amount=order.total)
#         return Response({
#             "key": settings.RAZORPAY_KEY_ID,  # public key id only; the SECRET never leaves the server
#             "razorpay_order_id": rp_order["id"],
#             "amount": amount_paise,
#             "currency": "INR",
#             "order_id": order.id,
#             "name": request.user.get_full_name() or request.user.username,
#             "email": request.user.email,
#             "phone": request.user.phone,
#         })


# class DemoPaymentView(APIView):
#     """
#     POST /api/payments/demo/ {order_id, method}
#     DEMO ONLY: works only when DEBUG=True and real Razorpay keys are NOT set.
#     No real money moves. In production (DEBUG=False) this endpoint is disabled.
#     """
#     METHODS = {"gpay", "phonepe", "paytm", "card"}

#     @transaction.atomic
#     def post(self, request):
#         if not settings.DEBUG or keys_configured():
#             return Response({"detail": "Demo payment is disabled."}, status=403)
#         method = request.data.get("method")
#         if method not in self.METHODS:
#             return Response({"detail": "Choose a payment method."}, status=400)
#         order = get_object_or_404(
#             Order.objects.select_for_update(), id=request.data.get("order_id"), user=request.user
#         )
#         if order.status != Order.Status.PENDING:
#             return Response({"detail": "This order is not waiting for payment."}, status=400)

#         tag = uuid.uuid4().hex[:10]
#         Payment.objects.create(
#             order=order, razorpay_order_id=f"demo_order_{tag}", razorpay_payment_id=f"demo_{method}_{tag}",
#             razorpay_signature="demo", amount=order.total, status=Payment.Status.SUCCESS,
#         )
#         order.status = Order.Status.PAID
#         order.save(update_fields=["status"])
#         return Response({"detail": "Demo payment successful.", "status": "SUCCESS", "order_id": order.id})


# class VerifyPaymentView(APIView):
#     """POST /api/payments/verify/  -> checks the Razorpay signature (HMAC SHA256)"""

#     @transaction.atomic
#     def post(self, request):
#         ser = VerifyPaymentSerializer(data=request.data)
#         ser.is_valid(raise_exception=True)
#         d = ser.validated_data
#         payment = get_object_or_404(
#             Payment.objects.select_for_update(), razorpay_order_id=d["razorpay_order_id"], order__user=request.user
#         )
#         if payment.status == Payment.Status.SUCCESS:  # idempotent: double clicks are safe
#             return Response({"detail": "Payment already verified.", "status": payment.status})
#         try:
#             razorpay_client().utility.verify_payment_signature(dict(d))
#         except SignatureVerificationError:
#             payment.status = Payment.Status.FAILED
#             payment.save(update_fields=["status", "updated_at"])
#             return Response({"detail": "Payment verification failed.", "status": payment.status}, status=400)

#         payment.razorpay_payment_id = d["razorpay_payment_id"]
#         payment.razorpay_signature = d["razorpay_signature"]
#         payment.status = Payment.Status.SUCCESS
#         payment.save()
#         payment.order.status = Order.Status.PAID
#         payment.order.save(update_fields=["status"])
#         return Response({"detail": "Payment successful.", "status": payment.status, "order_id": payment.order_id})


# class FailedPaymentView(APIView):
#     """POST /api/payments/failed/ {razorpay_order_id} -> called by JS on payment.failed / popup closed"""

#     def post(self, request):
#         ser = FailedPaymentSerializer(data=request.data)
#         ser.is_valid(raise_exception=True)
#         payment = get_object_or_404(
#             Payment, razorpay_order_id=ser.validated_data["razorpay_order_id"], order__user=request.user
#         )
#         if payment.status == Payment.Status.CREATED:
#             payment.status = Payment.Status.FAILED
#             payment.save(update_fields=["status", "updated_at"])
#         return Response({"status": payment.status})


# class PaymentStatusView(APIView):
#     """GET /api/payments/status/<order_id>/"""

#     def get(self, request, order_id):
#         payments = Payment.objects.filter(order_id=order_id, order__user=request.user)
#         return Response(PaymentSerializer(payments, many=True).data)





import logging
import uuid

import razorpay
from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from razorpay.errors import BadRequestError, SignatureVerificationError
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order

from .models import Payment, PaymentQR
from .serializers import (CreatePaymentSerializer, FailedPaymentSerializer,
                          PaymentSerializer, VerifyPaymentSerializer)

logger = logging.getLogger(__name__)


def razorpay_client():
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


def keys_configured():
    """False if .env still has empty / placeholder (xxxx, PASTE_...) Razorpay keys."""
    key_id = (settings.RAZORPAY_KEY_ID or "").strip()
    secret = (settings.RAZORPAY_KEY_SECRET or "").strip()
    if not key_id.startswith("rzp_") or not secret:
        return False
    bad = ("xxxx", "paste", "your_")
    return not any(b in key_id.lower() or b in secret.lower() for b in bad)


class CreatePaymentView(APIView):
    """POST /api/payments/create/ {order_id} -> Razorpay order details for checkout.js"""

    def post(self, request):
        ser = CreatePaymentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        order = get_object_or_404(Order, id=ser.validated_data["order_id"], user=request.user)
        if order.status != Order.Status.PENDING:
            return Response({"detail": "This order is not waiting for payment."}, status=400)

        amount_paise = int(order.total * 100)  # Razorpay needs the smallest unit (paise)

        if not keys_configured():
            if settings.DEBUG:
                # No real Razorpay keys yet: tell the browser to show the DEMO payment screen
                return Response({"demo": True, "order_id": order.id, "amount": amount_paise, "currency": "INR"})
            return Response(
                {"detail": "Razorpay keys are not set correctly in the .env file."}, status=500
            )

        try:
            rp_order = razorpay_client().order.create(
                {"amount": amount_paise, "currency": "INR", "receipt": f"order_{order.id}"}
            )
        except BadRequestError as e:
            logger.exception("Razorpay rejected the request")
            msg = "Razorpay rejected the keys (Authentication failed). Check Key Id and Secret in .env."
            if settings.DEBUG:
                msg = f"Razorpay error: {e}"
            return Response({"detail": msg}, status=502)
        except Exception as e:
            logger.exception("Razorpay order creation failed")
            msg = "Could not reach payment gateway. Try again."
            if settings.DEBUG:
                msg = f"Razorpay error: {e}"
            return Response({"detail": msg}, status=502)

        Payment.objects.create(order=order, razorpay_order_id=rp_order["id"], amount=order.total)
        return Response({
            "key": settings.RAZORPAY_KEY_ID,  # public key id only; the SECRET never leaves the server
            "razorpay_order_id": rp_order["id"],
            "amount": amount_paise,
            "currency": "INR",
            "order_id": order.id,
            "name": request.user.get_full_name() or request.user.username,
            "email": request.user.email,
            "phone": request.user.phone,
        })


class DemoPaymentView(APIView):
    """
    POST /api/payments/demo/ {order_id, method}
    DEMO ONLY: works only when DEBUG=True and real Razorpay keys are NOT set.
    No real money moves. In production (DEBUG=False) this endpoint is disabled.
    """
    METHODS = {"gpay", "phonepe", "paytm", "card"}

    @transaction.atomic
    def post(self, request):
        if not settings.DEBUG or keys_configured():
            return Response({"detail": "Demo payment is disabled."}, status=403)
        method = request.data.get("method")
        if method not in self.METHODS:
            return Response({"detail": "Choose a payment method."}, status=400)
        order = get_object_or_404(
            Order.objects.select_for_update(), id=request.data.get("order_id"), user=request.user
        )
        if order.status != Order.Status.PENDING:
            return Response({"detail": "This order is not waiting for payment."}, status=400)

        tag = uuid.uuid4().hex[:10]
        Payment.objects.create(
            order=order, razorpay_order_id=f"demo_order_{tag}", razorpay_payment_id=f"demo_{method}_{tag}",
            razorpay_signature="demo", amount=order.total, status=Payment.Status.SUCCESS,
        )
        order.status = Order.Status.PAID
        order.save(update_fields=["status"])
        return Response({"detail": "Demo payment successful.", "status": "SUCCESS", "order_id": order.id})


class PaymentQRView(APIView):
    """GET /api/payments/qr/ -> {"gpay": {"url": "...", "upi_id": "..."}, ...} (only methods with an uploaded QR photo)"""

    def get(self, request):
        data = {}
        for q in PaymentQR.objects.filter(is_active=True):
            data[q.method] = {"url": request.build_absolute_uri(q.image.url), "upi_id": q.upi_id}
        return Response(data)


class VerifyPaymentView(APIView):
    """POST /api/payments/verify/  -> checks the Razorpay signature (HMAC SHA256)"""

    @transaction.atomic
    def post(self, request):
        ser = VerifyPaymentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        payment = get_object_or_404(
            Payment.objects.select_for_update(), razorpay_order_id=d["razorpay_order_id"], order__user=request.user
        )
        if payment.status == Payment.Status.SUCCESS:  # idempotent: double clicks are safe
            return Response({"detail": "Payment already verified.", "status": payment.status})
        try:
            razorpay_client().utility.verify_payment_signature(dict(d))
        except SignatureVerificationError:
            payment.status = Payment.Status.FAILED
            payment.save(update_fields=["status", "updated_at"])
            return Response({"detail": "Payment verification failed.", "status": payment.status}, status=400)

        payment.razorpay_payment_id = d["razorpay_payment_id"]
        payment.razorpay_signature = d["razorpay_signature"]
        payment.status = Payment.Status.SUCCESS
        payment.save()
        payment.order.status = Order.Status.PAID
        payment.order.save(update_fields=["status"])
        return Response({"detail": "Payment successful.", "status": payment.status, "order_id": payment.order_id})


class FailedPaymentView(APIView):
    """POST /api/payments/failed/ {razorpay_order_id} -> called by JS on payment.failed / popup closed"""

    def post(self, request):
        ser = FailedPaymentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        payment = get_object_or_404(
            Payment, razorpay_order_id=ser.validated_data["razorpay_order_id"], order__user=request.user
        )
        if payment.status == Payment.Status.CREATED:
            payment.status = Payment.Status.FAILED
            payment.save(update_fields=["status", "updated_at"])
        return Response({"status": payment.status})


class PaymentStatusView(APIView):
    """GET /api/payments/status/<order_id>/"""

    def get(self, request, order_id):
        payments = Payment.objects.filter(order_id=order_id, order__user=request.user)
        return Response(PaymentSerializer(payments, many=True).data)