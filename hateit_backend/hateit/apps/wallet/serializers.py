from rest_framework import serializers
from .models import Wallet, WalletTransaction, PaymentOrder


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Wallet
        fields = ("id", "balance", "total_deposited", "total_spent", "charity_given", "updated_at")
        read_only_fields = fields


class WalletTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model  = WalletTransaction
        fields = ("id", "txn_type", "amount", "description", "reference", "created_at")


class CreateOrderSerializer(serializers.Serializer):
    AMOUNT_CHOICES = [10, 50, 100, 500]
    METHOD_CHOICES = ["upi", "card"]

    amount = serializers.ChoiceField(choices=AMOUNT_CHOICES)
    method = serializers.ChoiceField(choices=METHOD_CHOICES)


class VerifyPaymentSerializer(serializers.Serializer):
    razorpay_order_id   = serializers.CharField()
    razorpay_payment_id = serializers.CharField()
    razorpay_signature  = serializers.CharField()


class PaymentOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model  = PaymentOrder
        fields = ("id", "razorpay_order_id", "amount", "method", "status", "created_at")
