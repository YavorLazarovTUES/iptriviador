from django.urls import path

from .views import current_catalog, refresh_status, submit_refresh

urlpatterns = [
    path("api/catalog/", current_catalog, name="current-catalog"),
    path("api/catalog/refresh/", submit_refresh, name="submit-refresh"),
    path("api/catalog/refresh/<int:pk>/", refresh_status, name="refresh-status"),
]
