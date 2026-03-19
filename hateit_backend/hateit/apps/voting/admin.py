from django.contrib import admin
from .models import Category, VotableItem, Vote, VoteLog


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("slug", "label")


@admin.register(VotableItem)
class VotableItemAdmin(admin.ModelAdmin):
    list_display  = ("name", "category", "hate_count", "love_count", "is_active", "created_at")
    list_filter   = ("category", "is_active")
    search_fields = ("name",)
    list_editable = ("is_active",)
    ordering      = ("-hate_count",)


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display  = ("user", "item", "vote_type", "vote_count", "amount_paid", "charity_cut", "updated_at")
    list_filter   = ("vote_type",)
    search_fields = ("user__email", "item__name")
    readonly_fields = ("user", "item", "vote_type", "vote_count", "amount_paid", "charity_cut")


@admin.register(VoteLog)
class VoteLogAdmin(admin.ModelAdmin):
    list_display = ("vote", "delta", "amount_paid", "charity_cut", "created_at")
    readonly_fields = ("vote", "delta", "amount_paid", "charity_cut", "created_at")
