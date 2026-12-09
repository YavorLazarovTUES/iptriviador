import asyncio

from asgiref.sync import async_to_sync
from django.db import transaction

from .models import CatalogEntry, CatalogVersion, PublishedCatalog
from .sources import BRANCHES, fetch_branch


async def fetch_all(scenario):
    results = await asyncio.gather(*(fetch_branch(b, scenario) for b in BRANCHES))
    return dict(zip(BRANCHES, results))


def merge(results):
    books = {}
    for branch, rows in results.items():
        for row in rows:
            book = books.setdefault(row["isbn"], {"title": row["title"], "author": row["author"], "branches": {}})
            if (book["title"], book["author"]) != (row["title"], row["author"]):
                raise ValueError(f"conflict {row['isbn']}")
            book["branches"][branch] = row["copies"]
    return books


def publish(job, books):
    with transaction.atomic():
        version = CatalogVersion.objects.create()
        for isbn, b in books.items():
            CatalogEntry.objects.create(version=version, isbn=isbn, title=b["title"], author=b["author"],
                                        branches=b["branches"], total_copies=sum(b["branches"].values()))
        published = PublishedCatalog.objects.get(pk=1)
        published.version = version
        published.save()
        job.status = "succeeded"
        job.save()


def run_job(job):
    job.status = "running"
    job.save()
    try:
        books = merge(async_to_sync(fetch_all)(job.scenario))
        publish(job, books)
    except Exception as e:
        job.status = "failed"
        job.error = str(e)
        job.save()
