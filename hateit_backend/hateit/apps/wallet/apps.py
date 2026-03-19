from django.apps import AppConfig


class WalletConfig(AppConfig):
    name = "hateit.apps.wallet"
    label = "wallet"
    verbose_name = "Wallet"

    def ready(self):
        import hateit.apps.wallet.signals  # noqa
