from asgiref.sync import async_to_sync
from django.test import TestCase

from .sources import SourceUnavailable, fetch_branch


class StarterSmokeTests(TestCase):
    def test_seed_catalog_is_readable(self):
        response = self.client.get("/api/catalog/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["books"][0]["total_copies"], 1)

    def test_fake_sources(self):
        fetch = async_to_sync(fetch_branch)
        self.assertEqual(fetch("north")[0]["copies"], 3)
        self.assertNotEqual(fetch("north", "conflict")[0]["title"], fetch("north")[0]["title"])
        with self.assertRaises(SourceUnavailable):
            fetch("south", "source_error")


from unittest import mock

from django.core.management import call_command
from django.db import DatabaseError

from .models import CatalogEntry, CatalogVersion, PublishedCatalog, RefreshJob


class RefreshTests(TestCase):
    def submit(self, body):
        return self.client.post("/api/catalog/refresh/", body, content_type="application/json")

    def run_command(self):
        call_command("refresh_catalog", stdout=mock.MagicMock())

    def active_version(self):
        return PublishedCatalog.objects.get(pk=1).version_id

    def test_success_publishes_merged_catalog(self):
        old = self.active_version()
        response = self.submit("{}")
        self.assertEqual(response.status_code, 202)
        self.assertEqual(response.json()["status"], "pending")
        self.assertEqual(self.active_version(), old)

        self.run_command()
        job = RefreshJob.objects.get(pk=response.json()["id"])
        self.assertEqual(job.status, "succeeded")
        books = {b["isbn"]: b for b in self.client.get("/api/catalog/").json()["books"]}
        self.assertEqual(len(books), 3)
        self.assertEqual(books["9783161484100"]["total_copies"], 5)
        self.assertEqual(books["9783161484100"]["branches"], {"central": 2, "north": 3, "south": 0})
        self.assertEqual(books["9780132350884"]["total_copies"], 5)
        self.assertEqual(books["9780132350884"]["branches"], {"central": 1, "south": 4})
        self.assertEqual(books["9780201616224"]["total_copies"], 2)
        self.assertTrue(CatalogVersion.objects.filter(pk=old).exists())

    def test_conflict_keeps_old_version(self):
        old = self.active_version()
        job_id = self.submit('{"scenario": "conflict"}').json()["id"]
        self.run_command()
        data = self.client.get(f"/api/catalog/refresh/{job_id}/").json()
        self.assertEqual(data["status"], "failed")
        self.assertIn("9783161484100", data["error"])
        self.assertEqual(self.active_version(), old)

    def test_source_error_keeps_old_version(self):
        old = self.active_version()
        job_id = self.submit('{"scenario": "source_error"}').json()["id"]
        self.run_command()
        data = self.client.get(f"/api/catalog/refresh/{job_id}/").json()
        self.assertEqual(data["status"], "failed")
        self.assertIn("south", data["error"])
        self.assertEqual(self.active_version(), old)

    def test_write_error_rolls_back(self):
        old = self.active_version()
        job_id = self.submit("{}").json()["id"]
        with mock.patch.object(PublishedCatalog, "save", side_effect=DatabaseError("disk full")):
            self.run_command()
        job = RefreshJob.objects.get(pk=job_id)
        self.assertEqual(job.status, "failed")
        self.assertIn("disk full", job.error)
        self.assertEqual(self.active_version(), old)
        self.assertEqual(CatalogVersion.objects.count(), 1)
        self.assertEqual(CatalogEntry.objects.count(), 1)

    def test_repeated_submit_returns_active_job(self):
        first = self.submit('{"scenario": "conflict"}').json()
        second = self.submit('{"scenario": "success"}').json()
        self.assertEqual(first, second)
        self.assertEqual(RefreshJob.objects.count(), 1)
        self.assertEqual(RefreshJob.objects.get().scenario, "conflict")

    def test_bad_requests(self):
        for body in ["not json", "[1, 2]", '{"scenario": "nope"}']:
            self.assertEqual(self.submit(body).status_code, 400)
        self.assertEqual(RefreshJob.objects.count(), 0)
        self.assertEqual(self.client.get("/api/catalog/refresh/999/").status_code, 404)

    def test_command_without_pending_job_does_nothing(self):
        old = self.active_version()
        self.run_command()
        self.assertEqual(self.active_version(), old)
