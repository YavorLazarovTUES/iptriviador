from django.db import migrations


def seed_catalog(apps, schema_editor):
    using = schema_editor.connection.alias
    Version = apps.get_model("catalog", "CatalogVersion")
    Entry = apps.get_model("catalog", "CatalogEntry")
    Published = apps.get_model("catalog", "PublishedCatalog")
    version = Version.objects.using(using).create()
    Entry.objects.using(using).create(
        version_id=version.pk,
        isbn="9783161484100",
        title="Под игото",
        author="Иван Вазов",
        branches={"central": 1},
        total_copies=1,
    )
    Published.objects.using(using).create(pk=1, version_id=version.pk)


def unseed_catalog(apps, schema_editor):
    using = schema_editor.connection.alias
    Published = apps.get_model("catalog", "PublishedCatalog")
    Published.objects.using(using).filter(pk=1).delete()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]
    operations = [migrations.RunPython(seed_catalog, unseed_catalog)]
