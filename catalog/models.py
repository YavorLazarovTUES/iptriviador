from django.db import models


class CatalogVersion(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)


class CatalogEntry(models.Model):
    version = models.ForeignKey(CatalogVersion, related_name="entries", on_delete=models.CASCADE)
    isbn = models.CharField(max_length=13)
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    branches = models.JSONField(default=dict)
    total_copies = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["version", "isbn"], name="catalog_unique_version_isbn")
        ]


class PublishedCatalog(models.Model):
    # The migration creates the singleton row with pk=1. Readers follow this pointer.
    version = models.ForeignKey(CatalogVersion, on_delete=models.PROTECT)


class RefreshJob(models.Model):
    STATUSES = ["pending", "running", "succeeded", "failed"]

    scenario = models.CharField(max_length=20, default="success")
    status = models.CharField(max_length=10, choices=[(s, s) for s in STATUSES], default="pending")
    error = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
