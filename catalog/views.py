import json

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import PublishedCatalog, RefreshJob
from .sources import SCENARIOS


@require_GET
def current_catalog(request):
    published = get_object_or_404(PublishedCatalog, pk=1)
    entries = published.version.entries.order_by("isbn").values(
        "isbn", "title", "author", "branches", "total_copies"
    )
    return JsonResponse({"version_id": published.version_id, "books": list(entries)})


@csrf_exempt
@require_POST
def submit_refresh(request):
    try:
        data = json.loads(request.body)
    except ValueError:
        return JsonResponse({"error": "bad json"}, status=400)
    if not isinstance(data, dict) or data.get("scenario", "success") not in SCENARIOS:
        return JsonResponse({"error": "bad request"}, status=400)

    job = RefreshJob.objects.filter(status__in=["pending", "running"]).first()
    if not job:
        job = RefreshJob.objects.create(scenario=data.get("scenario", "success"))
    return JsonResponse({"id": job.id, "status": job.status}, status=202)


@require_GET
def refresh_status(request, pk):
    job = get_object_or_404(RefreshJob, pk=pk)
    return JsonResponse({"id": job.id, "status": job.status, "error": job.error})
