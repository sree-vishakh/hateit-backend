from django.urls import path
from .views import CategoryListView, ItemListCreateView, ItemDetailView, CastVoteView, MyVotesView

urlpatterns = [
    path("categories/",      CategoryListView.as_view(),   name="voting-categories"),
    path("items/",           ItemListCreateView.as_view(), name="voting-items"),
    path("items/<int:pk>/",  ItemDetailView.as_view(),     name="voting-item-detail"),
    path("cast/",            CastVoteView.as_view(),       name="voting-cast"),
    path("my-votes/",        MyVotesView.as_view(),        name="voting-my-votes"),
]
