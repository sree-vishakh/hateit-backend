"""
Wallet payment service using Razorpay.

Flow:
  1. Client calls POST /wallet/create-order/  →  Razorpay order created, order_id returned
  2. Client completes payment in Razorpay checkout (UPI / Card)
  3. Client calls POST /wallet/verify-payment/ with payment_id + signature
  4. Server verifies HMAC signature, credits wallet, marks order paid
"""
import hashlib
import hmac
from decimal import Decimal

import razorpay
from django.conf import settings
from django.db import transaction

from .models import Wallet, WalletTransaction, PaymentOrder


class PaymentVerificationError(Exception):
    pass


def get_razorpay_client():
    return razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )


class WalletService:

    @staticmethod
    def create_order(user, amount_inr: Decimal, method: str) -> PaymentOrder:
        """Creates a Razorpay order and stores it in DB."""
        client = get_razorpay_client()
        amount_paise = int(amount_inr * 100)   # Razorpay uses paise

        rz_order = client.order.create({
            "amount":   amount_paise,
            "currency": "INR",
            "receipt":  f"hateit_{user.pk}",
            "notes":    {"user_id": str(user.pk), "method": method},
        })

        order = PaymentOrder.objects.create(
            user=user,
            razorpay_order_id=rz_order["id"],
            amount=amount_inr,
            method=method,
        )
        return order

    @staticmethod
    @transaction.atomic
    def verify_and_credit(user, razorpay_order_id: str,
                          razorpay_payment_id: str, razorpay_signature: str) -> Wallet:
        """
        Verifies Razorpay HMAC signature.
        On success: marks order paid, credits wallet, logs transaction.
        """
        # 1. Fetch the order (lock row)
        try:
            order = PaymentOrder.objects.select_for_update().get(
                razorpay_order_id=razorpay_order_id, user=user
            )
        except PaymentOrder.DoesNotExist:
            raise PaymentVerificationError("Order not found.")

        if order.status == PaymentOrder.STATUS_PAID:
            raise PaymentVerificationError("Order already processed.")

        # 2. Verify HMAC
        expected = hmac.new(
            settings.RAZORPAY_KEY_SECRET.encode(),
            f"{razorpay_order_id}|{razorpay_payment_id}".encode(),
            hashlib.sha256,
        ).hexdigest()

        if not hmac.compare_digest(expected, razorpay_signature):
            order.status = PaymentOrder.STATUS_FAILED
            order.save(update_fields=["status"])
            raise PaymentVerificationError("Signature mismatch — payment not verified.")

        # 3. Mark order paid
        order.razorpay_payment_id = razorpay_payment_id
        order.razorpay_signature  = razorpay_signature
        order.status              = PaymentOrder.STATUS_PAID
        order.save()

        # 4. Credit wallet
        wallet = Wallet.objects.select_for_update().get(user=user)
        wallet.balance         += order.amount
        wallet.total_deposited += order.amount
        wallet.save(update_fields=["balance", "total_deposited"])

        # 5. Log transaction
        WalletTransaction.objects.create(
            wallet=wallet,
            txn_type=WalletTransaction.TXN_DEPOSIT,
            amount=order.amount,
            description=f"Top-up via {order.method.upper()}",
            reference=razorpay_payment_id,
        )

        return wallet
