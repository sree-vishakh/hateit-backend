from rest_framework import serializers
from django.conf import settings
from .models import Category, VotableItem, Vote, VoteLog


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Category
        fields = ("id", "slug", "label")


class VotableItemSerializer(serializers.ModelSerializer):
    category     = CategorySerializer(read_only=True)
    category_id  = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category", write_only=True
    )
    total_votes  = serializers.ReadOnlyField()
    hate_percent = serializers.ReadOnlyField()

    class Meta:
        model  = VotableItem
        fields = (
            "id", "category", "category_id", "name", "description",
            "image", "hate_count", "love_count", "total_votes",
            "hate_percent", "is_active", "created_at",
        )
        read_only_fields = ("hate_count", "love_count", "created_at")


class CastVoteSerializer(serializers.Serializer):
    item_id    = serializers.IntegerField()
    vote_type  = serializers.ChoiceField(choices=["hate", "love"])
    vote_count = serializers.IntegerField(min_value=1, max_value=1000, default=1)

    def validate_item_id(self, value):
        if not VotableItem.objects.filter(pk=value, is_active=True).exists():
            raise serializers.ValidationError("Item not found or inactive.")
        return value


class VoteSerializer(serializers.ModelSerializer):
    item = VotableItemSerializer(read_only=True)

    class Meta:
        model  = Vote
        fields = ("id", "item", "vote_type", "vote_count", "amount_paid", "charity_cut", "created_at")
