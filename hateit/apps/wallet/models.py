from django.db import models
from django.conf import settings
from django.utils import timezone


class Wallet(models.Model):
    user             = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wallet")
    balance          = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_deposited  = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_spent      = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    charity_given    = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at       = models.DateTimeField(default=timezone.now)
    updated_at       = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "hi_wallets"

    def __str__(self):
        return f"{self.user.email} — ₹{self.balance}"


class WalletTransaction(models.Model):
    TXN_DEPOSIT = "deposit"
    TXN_VOTE    = "vote"
    TXN_REFUND  = "refund"
    TXN_TYPES   = [(TXN_DEPOSIT, "Deposit"), (TXN_VOTE, "Vote Debit"), (TXN_REFUND, "Refund")]

    wallet      = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name="transactions")
    txn_type    = models.CharField(max_length=10, choices=TXN_TYPES)
    amount      = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=500, blank=True)
    reference   = models.CharField(max_length=200, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "hi_wallet_txn"
        ordering = ["-created_at"]


class PaymentOrder(models.Model):
    STATUS_CREATED  = "created"
    STATUS_PAID     = "paid"
    STATUS_FAILED   = "failed"
    STATUSES        = [(STATUS_CREATED, "Created"), (STATUS_PAID, "Paid"), (STATUS_FAILED, "Failed")]

    METHOD_UPI  = "upi"
    METHOD_CARD = "card"
    METHODS     = [(METHOD_UPI, "UPI"), (METHOD_CARD, "Card")]

    user                = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="payment_orders")
    razorpay_order_id   = models.CharField(max_length=100, unique=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True)
    razorpay_signature  = models.CharField(max_length=300, blank=True)
    amount              = models.DecimalField(max_digits=10, decimal_places=2)
    method              = models.CharField(max_length=4, choices=METHODS, default=METHOD_UPI)
    status              = models.CharField(max_length=10, choices=STATUSES, default=STATUS_CREATED)
    created_at          = models.DateTimeField(auto_now_add=True)
    updated_at          = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "hi_payment_orders"
        ordering = ["-created_at"]
