"""
Celery async tasks for Hateit.

Tasks:
  - verify_pending_payments   : poll Razorpay for any orders stuck in 'created' > 15 min
  - recalculate_item_counters : re-sync denormalised hate/love counts from Vote table
  - send_charity_report       : (stub) periodic charity totals for admin
"""
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def verify_pending_payment(self, order_id: int):
    """
    Called after order creation to poll Razorpay if the client never
    called /verify-payment/ (e.g. app crash after payment succeeded).
    """
    from hateit.apps.wallet.models import PaymentOrder
    from hateit.apps.wallet.services import WalletService
    import razorpay
    from django.conf import settings

    try:
        order = PaymentOrder.objects.get(pk=order_id)
        if order.status != PaymentOrder.STATUS_CREATED:
            return  # already resolved

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        rz_order = client.order.fetch(order.razorpay_order_id)

        if rz_order["status"] == "paid":
            payments = client.order.payments(order.razorpay_order_id)
            payment  = payments["items"][0]
            WalletService.verify_and_credit(
                user=order.user,
                razorpay_order_id=order.razorpay_order_id,
                razorpay_payment_id=payment["id"],
                razorpay_signature="",   # skip sig check in async recovery
            )
            logger.info("Auto-recovered payment for order %s", order.razorpay_order_id)

        elif rz_order["status"] == "expired":
            order.status = PaymentOrder.STATUS_FAILED
            order.save(update_fields=["status"])

    except Exception as exc:
        logger.exception("verify_pending_payment error: %s", exc)
        raise self.retry(exc=exc)


@shared_task
def recalculate_item_counters():
    """
    Re-sync hate_count / love_count from HI_VOTES.
    Run nightly via Celery Beat to correct any drift.
    """
    from django.db.models import Sum, Q
    from hateit.apps.voting.models import VotableItem, Vote

    items = VotableItem.objects.all()
    for item in items:
        hate = Vote.objects.filter(item=item, vote_type="hate").aggregate(s=Sum("vote_count"))["s"] or 0
        love = Vote.objects.filter(item=item, vote_type="love").aggregate(s=Sum("vote_count"))["s"] or 0
        VotableItem.objects.filter(pk=item.pk).update(hate_count=hate, love_count=love)

    logger.info("recalculate_item_counters: updated %d items", items.count())


@shared_task
def send_charity_report():
    """Stub: email charity totals to admins weekly."""
    from django.db.models import Sum
    from hateit.apps.wallet.models import Wallet

    total = Wallet.objects.aggregate(t=Sum("charity_given"))["t"] or 0
    logger.info("Weekly charity report: ₹%s total raised", total)
    # TODO: integrate Django email backend to send report
