from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Sum

from hateit.apps.voting.models import VotableItem, Category
from hateit.apps.voting.serializers import VotableItemSerializer
from hateit.apps.wallet.models import Wallet


class Top100View(generics.ListAPIView):
    """
    GET /api/v1/leaderboard/top100/?type=hate|love&category=common
    Returns up to 100 items ranked by hate_count or love_count.
    Category filter is optional.
    """
    serializer_class   = VotableItemSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class   = None   # return full 100 without pagination

    def get_queryset(self):
        vote_type = self.request.query_params.get("type", "hate")
        category  = self.request.query_params.get("category", None)

        order_field = "-hate_count" if vote_type != "love" else "-love_count"
        qs = VotableItem.objects.filter(is_active=True).select_related("category")

        if category:
            qs = qs.filter(category__slug=category)

        return qs.order_by(order_field)[:100]


class CharityStatsView(APIView):
    """
    GET /api/v1/leaderboard/charity/
    Returns total charity collected platform-wide and top donors.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        from django.contrib.auth import get_user_model
        User = get_user_model()

        total = Wallet.objects.aggregate(total=Sum("charity_given"))["total"] or 0
        top_donors = (
            User.objects
            .filter(total_charity_given__gt=0)
            .order_by("-total_charity_given")
            .values("username", "display_name", "total_charity_given")[:10]
        )

        return Response({
            "total_charity_given_inr": str(total),
            "top_donors": list(top_donors),
        })


class GlobalStatsView(APIView):
    """
    GET /api/v1/leaderboard/stats/
    High-level numbers shown in the site header.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        from django.contrib.auth import get_user_model
        from django.db.models import Sum as S
        from hateit.apps.voting.models import Vote

        User = get_user_model()

        total_votes    = Vote.objects.aggregate(s=S("vote_count"))["s"] or 0
        total_users    = User.objects.filter(is_active=True).count()
        total_items    = VotableItem.objects.filter(is_active=True).count()
        total_charity  = Wallet.objects.aggregate(s=S("charity_given"))["s"] or 0

        return Response({
            "total_votes":           total_votes,
            "total_users":           total_users,
            "total_items":           total_items,
            "total_charity_inr":     str(total_charity),
        })
