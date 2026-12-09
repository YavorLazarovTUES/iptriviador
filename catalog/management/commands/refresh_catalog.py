from django.core.management.base import BaseCommand

from catalog.models import RefreshJob
from catalog.services import run_job


class Command(BaseCommand):
    def handle(self, *args, **options):
        job = RefreshJob.objects.filter(status="pending").order_by("id").first()
        if not job:
            self.stdout.write("no jobs")
            return
        run_job(job)
        self.stdout.write(f"job {job.id} {job.status}")
