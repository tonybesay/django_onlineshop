from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from django.views.generic import RedirectView  # <-- NUEVO


urlpatterns = [
    path("", include("core.urls", namespace="core")), 
    path("catalog/", include("catalog.urls", namespace="catalog")),
    path("orders/", include("orders.urls", namespace="orders")),
    path("accounts/", include("accounts.urls", namespace="accounts")),   
    path("accounts/", include("django.contrib.auth.urls")),              # <-- Login/Logout/Password Reset
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)