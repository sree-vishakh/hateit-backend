from rest_framework import serializers
from .models import Wallet, WalletTransaction, PaymentOrder


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model        = Wallet
        fields       = ("id", "balance", "total_deposited", "total_spent", "charity_given", "updated_at")
        read_only_fields = fields


class WalletTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model  = WalletTransaction
        fields = ("id", "txn_type", "amount", "description", "reference", "created_at")


class CreateOrderSerializer(serializers.Serializer):
    amount = serializers.ChoiceField(choices=[10, 50, 100, 500])
    method = serializers.ChoiceField(choices=["upi", "card"])


class VerifyPaymentSerializer(serializers.Serializer):
    razorpay_order_id   = serializers.CharField()
    razorpay_payment_id = serializers.CharField()
    razorpay_signature  = serializers.CharField()
