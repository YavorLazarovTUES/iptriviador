from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from .models import PublishedCatalog


@require_GET
def current_catalog(request):
    published = get_object_or_404(PublishedCatalog, pk=1)
    entries = published.version.entries.order_by("isbn").values(
        "isbn", "title", "author", "branches", "total_copies"
    )
    return JsonResponse({"version_id": published.version_id, "books": list(entries)})
