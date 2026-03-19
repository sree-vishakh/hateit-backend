from django.urls import path
from .views import WalletDetailView, TransactionListView, CreateOrderView, VerifyPaymentView

urlpatterns = [
    path("",                 WalletDetailView.as_view(),    name="wallet-detail"),
    path("transactions/",    TransactionListView.as_view(), name="wallet-transactions"),
    path("create-order/",    CreateOrderView.as_view(),     name="wallet-create-order"),
    path("verify-payment/",  VerifyPaymentView.as_view(),   name="wallet-verify-payment"),
]
