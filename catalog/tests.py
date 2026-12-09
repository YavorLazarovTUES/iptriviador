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
