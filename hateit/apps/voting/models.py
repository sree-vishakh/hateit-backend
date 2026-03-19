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
        db_table = "hi_categories"

    def __str__(self):
        return self.label


class VotableItem(models.Model):
    category    = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="items")
    name        = models.CharField(max_length=200)
    description = models.CharField(max_length=1000, blank=True)
    image       = models.ImageField(upload_to="items/", blank=True, null=True)
    created_by  = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="submitted_items")
    created_at  = models.DateTimeField(default=timezone.now)
    is_active   = models.BooleanField(default=True)
    hate_count  = models.PositiveIntegerField(default=0)
    love_count  = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "hi_votable_items"
        unique_together = [("category", "name")]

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
    VOTE_HATE = "hate"
    VOTE_LOVE = "love"
    VOTE_CHOICES = [(VOTE_HATE, "Hate"), (VOTE_LOVE, "Love")]

    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="votes")
    item        = models.ForeignKey(VotableItem, on_delete=models.CASCADE, related_name="votes")
    vote_type   = models.CharField(max_length=4, choices=VOTE_CHOICES)
    vote_count  = models.PositiveIntegerField(default=1)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    charity_cut = models.DecimalField(max_digits=10, decimal_places=2)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "hi_votes"
        unique_together = [("user", "item", "vote_type")]

    def __str__(self):
        return f"{self.user} {self.vote_type}s {self.item} x{self.vote_count}"


class VoteLog(models.Model):
    vote        = models.ForeignKey(Vote, on_delete=models.CASCADE, related_name="logs")
    delta       = models.PositiveIntegerField()
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    charity_cut = models.DecimalField(max_digits=10, decimal_places=2)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "hi_vote_logs"
        ordering = ["-created_at"]
