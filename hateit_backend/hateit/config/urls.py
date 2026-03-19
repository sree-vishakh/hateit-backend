from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerUIView

urlpatterns = [
    path("admin/", admin.site.urls),

    # API v1
    path("api/v1/auth/",        include("hateit.apps.accounts.urls")),
    path("api/v1/voting/",      include("hateit.apps.voting.urls")),
    path("api/v1/wallet/",      include("hateit.apps.wallet.urls")),
    path("api/v1/leaderboard/", include("hateit.apps.leaderboard.urls")),

    # OpenAPI docs
    path("api/schema/",  SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/",    SpectacularSwaggerUIView.as_view(url_name="schema"), name="swagger-ui"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
