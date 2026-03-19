from rest_framework import generics, permissions, status, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category, VotableItem, Vote
from .serializers import CategorySerializer, VotableItemSerializer, CastVoteSerializer, VoteSerializer
from .services import VotingService, InsufficientBalanceError


class CategoryListView(generics.ListAPIView):
    queryset           = Category.objects.all()
    serializer_class   = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ItemListCreateView(generics.ListCreateAPIView):
    serializer_class = VotableItemSerializer
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category__slug", "is_active"]
    search_fields    = ["name", "description"]
    ordering_fields  = ["hate_count", "love_count", "created_at"]
    ordering         = ["-hate_count"]

    def get_queryset(self):
        return VotableItem.objects.filter(is_active=True).select_related("category")

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ItemDetailView(generics.RetrieveAPIView):
    queryset           = VotableItem.objects.filter(is_active=True).select_related("category")
    serializer_class   = VotableItemSerializer
    permission_classes = [permissions.AllowAny]


class CastVoteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = CastVoteSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            vote = VotingService.cast_vote(
                user=request.user,
                item_id=data["item_id"],
                vote_type=data["vote_type"],
                vote_count=data["vote_count"],
            )
        except InsufficientBalanceError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_402_PAYMENT_REQUIRED)
        return Response(VoteSerializer(vote).data, status=status.HTTP_200_OK)


class MyVotesView(generics.ListAPIView):
    serializer_class   = VoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Vote.objects.filter(user=self.request.user).select_related("item", "item__category").order_by("-updated_at")
