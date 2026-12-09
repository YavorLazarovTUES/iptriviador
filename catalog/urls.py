from django.urls import path

from .views import current_catalog

urlpatterns = [path("api/catalog/", current_catalog, name="current-catalog")]
