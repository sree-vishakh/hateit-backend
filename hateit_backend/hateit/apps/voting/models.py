from django.db import models
from django.conf import settings
from django.utils import timezone


class Category(models.Model):
    CATEGORY_CHOICES = [
        ("common",     "Common"),
        ("people",     "People"),
        ("countries",  "Countries"),
        ("religion",   "Religion"),
        ("characters", "Characters"),
        ("movies",     "Movies"),
        ("books",      "Books"),
    ]
    slug  = models.CharField(max_length=20, unique=True, choices=CATEGORY_CHOICES)
    label = models.CharField(max_length=50)

    class Meta:
        db_table = "HI_CATEGORIES"

    def __str__(self):
        return self.label


class VotableItem(models.Model):
    """An entity that can be hated or loved (person, country, movie, etc.)"""
    category    = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="items")
    name        = models.CharField(max_length=200)
    description = models.CharField(max_length=1000, blank=True)
    image       = models.ImageField(upload_to="items/", blank=True, null=True)
    created_by  = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="submitted_items"
    )
    created_at  = models.DateTimeField(default=timezone.now)
    is_active   = models.BooleanField(default=True)

    # Denormalised counters for fast reads (updated atomically via F())
    hate_count  = models.PositiveIntegerField(default=0)
    love_count  = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "HI_VOTABLE_ITEMS"
        unique_together = [("category", "name")]
        indexes = [
            models.Index(fields=["category", "-hate_count"], name="idx_item_category_hate"),
            models.Index(fields=["-hate_count"],             name="idx_item_hate_global"),
            models.Index(fields=["-love_count"],             name="idx_item_love_global"),
        ]

    def __str__(self):
        return f"{self.name} ({self.category})"

    @property
    def total_votes(self):
        return self.hate_count + self.love_count

    @property
    def hate_percent(self):
        if self.total_votes == 0:
            return 0
        return round((self.hate_count / self.total_votes) * 100, 1)


class Vote(models.Model):
    """
    Aggregated vote record: one row per user+item combination.
    Updated atomically; individual vote events live in VoteLog.
    """
    VOTE_HATE = "hate"
    VOTE_LOVE = "love"
    VOTE_CHOICES = [(VOTE_HATE, "Hate"), (VOTE_LOVE, "Love")]

    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="votes")
    item        = models.ForeignKey(VotableItem, on_delete=models.CASCADE, related_name="votes")
    vote_type   = models.CharField(max_length=4, choices=VOTE_CHOICES)
    vote_count  = models.PositiveIntegerField(default=1)   # multi-vote support
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)  # ₹1 × count
    charity_cut = models.DecimalField(max_digits=10, decimal_places=2)  # 70% of amount_paid
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "HI_VOTES"
        unique_together = [("user", "item", "vote_type")]

    def __str__(self):
        return f"{self.user} {self.vote_type}s {self.item} ×{self.vote_count}"


class VoteLog(models.Model):
    """
    Immutable audit trail for every voting transaction.
    Used for charity accounting and fraud detection.
    """
    vote        = models.ForeignKey(Vote, on_delete=models.CASCADE, related_name="logs")
    delta       = models.PositiveIntegerField()   # how many votes were added this event
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    charity_cut = models.DecimalField(max_digits=10, decimal_places=2)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "HI_VOTE_LOGS"
        ordering = ["-created_at"]
