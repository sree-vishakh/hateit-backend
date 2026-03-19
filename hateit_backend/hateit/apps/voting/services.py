"""
services.py — Voting business logic

All vote operations are wrapped in a single DB transaction so that
wallet deduction and vote counter increments are always consistent.
"""
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import F

from .models import Vote, VoteLog, VotableItem
from hateit.apps.wallet.models import Wallet, WalletTransaction


class InsufficientBalanceError(Exception):
    pass


class VotingService:

    @staticmethod
    @transaction.atomic
    def cast_vote(user, item_id: int, vote_type: str, vote_count: int = 1) -> Vote:
        """
        Deducts ₹vote_count from the user's wallet, records vote,
        updates item counters and charity tally — all atomically.
        """
        cost        = Decimal(str(settings.VOTE_COST_INR)) * vote_count
        charity_cut = (cost * Decimal(str(settings.CHARITY_PROFIT_SPLIT))).quantize(Decimal("0.01"))

        # 1. Lock the wallet row (SELECT FOR UPDATE)
        wallet = Wallet.objects.select_for_update().get(user=user)
        if wallet.balance < cost:
            raise InsufficientBalanceError(
                f"Need ₹{cost}, but wallet only has ₹{wallet.balance}."
            )

        # 2. Deduct wallet
        wallet.balance       -= cost
        wallet.total_spent   += cost
        wallet.charity_given += charity_cut
        wallet.save(update_fields=["balance", "total_spent", "charity_given"])

        # 3. Record wallet transaction
        WalletTransaction.objects.create(
            wallet=wallet,
            txn_type=WalletTransaction.TXN_VOTE,
            amount=-cost,
            description=f"{vote_count}× {vote_type} on item #{item_id}",
        )

        # 4. Upsert Vote aggregate
        vote, created = Vote.objects.select_for_update().get_or_create(
            user=user, item_id=item_id, vote_type=vote_type,
            defaults={
                "vote_count":  vote_count,
                "amount_paid": cost,
                "charity_cut": charity_cut,
            },
        )
        if not created:
            vote.vote_count  += vote_count
            vote.amount_paid += cost
            vote.charity_cut += charity_cut
            vote.save(update_fields=["vote_count", "amount_paid", "charity_cut"])

        # 5. Append immutable log entry
        VoteLog.objects.create(
            vote=vote,
            delta=vote_count,
            amount_paid=cost,
            charity_cut=charity_cut,
        )

        # 6. Increment item counter (F() avoids race conditions)
        counter_field = "hate_count" if vote_type == "hate" else "love_count"
        VotableItem.objects.filter(pk=item_id).update(
            **{counter_field: F(counter_field) + vote_count}
        )

        # 7. Update user's total charity given (denorm)
        user.__class__.objects.filter(pk=user.pk).update(
            total_charity_given=F("total_charity_given") + charity_cut
        )

        return vote
