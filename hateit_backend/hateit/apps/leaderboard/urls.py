from django.urls import path
from .views import Top100View, CharityStatsView, GlobalStatsView

urlpatterns = [
    path("top100/",  Top100View.as_view(),       name="leaderboard-top100"),
    path("charity/", CharityStatsView.as_view(),  name="leaderboard-charity"),
    path("stats/",   GlobalStatsView.as_view(),   name="leaderboard-stats"),
]
