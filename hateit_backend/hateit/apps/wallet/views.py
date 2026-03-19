from decimal import Decimal
from django.conf import settings
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Wallet, WalletTransaction
from .serializers import (
    WalletSerializer, WalletTransactionSerializer,
    CreateOrderSerializer, VerifyPaymentSerializer, PaymentOrderSerializer,
)
from .services import WalletService, PaymentVerificationError


class WalletDetailView(generics.RetrieveAPIView):
    """GET /api/v1/wallet/  — current user's wallet summary"""
    serializer_class   = WalletSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.wallet


class TransactionListView(generics.ListAPIView):
    """GET /api/v1/wallet/transactions/  — paginated ledger"""
    serializer_class   = WalletTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return WalletTransaction.objects.filter(wallet__user=self.request.user)


class CreateOrderView(APIView):
    """
    POST /api/v1/wallet/create-order/
    Body: { amount: 10|50|100|500, method: "upi"|"card" }
    Returns: { razorpay_order_id, amount, key_id }
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        order = WalletService.create_order(
            user=request.user,
            amount_inr=Decimal(str(data["amount"])),
            method=data["method"],
        )
        return Response(
            {
                "razorpay_order_id": order.razorpay_order_id,
                "amount":            str(order.amount),
                "key_id":            settings.RAZORPAY_KEY_ID,
                "currency":          "INR",
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyPaymentView(APIView):
    """
    POST /api/v1/wallet/verify-payment/
    Body: { razorpay_order_id, razorpay_payment_id, razorpay_signature }
    Credits wallet on valid signature.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = VerifyPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            wallet = WalletService.verify_and_credit(
                user=request.user,
                razorpay_order_id=data["razorpay_order_id"],
                razorpay_payment_id=data["razorpay_payment_id"],
                razorpay_signature=data["razorpay_signature"],
            )
        except PaymentVerificationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {
                "detail":  "Payment verified. Wallet credited.",
                "balance": str(wallet.balance),
            },
            status=status.HTTP_200_OK,
        )
