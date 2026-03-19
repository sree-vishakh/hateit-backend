from django.contrib import admin
from .models import Wallet, WalletTransaction, PaymentOrder


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display  = ("user", "balance", "total_deposited", "total_spent", "charity_given", "updated_at")
    search_fields = ("user__email",)
    readonly_fields = ("user", "total_deposited", "total_spent", "charity_given")


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display  = ("wallet", "txn_type", "amount", "description", "reference", "created_at")
    list_filter   = ("txn_type",)
    search_fields = ("wallet__user__email", "reference")
    readonly_fields = ("wallet", "txn_type", "amount", "description", "reference", "created_at")


@admin.register(PaymentOrder)
class PaymentOrderAdmin(admin.ModelAdmin):
    list_display  = ("razorpay_order_id", "user", "amount", "method", "status", "created_at")
    list_filter   = ("status", "method")
    search_fields = ("razorpay_order_id", "user__email")
    readonly_fields = (
        "razorpay_order_id", "razorpay_payment_id", "razorpay_signature",
        "user", "amount", "method", "created_at",
    )
