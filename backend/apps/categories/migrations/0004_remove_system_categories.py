from django.db import migrations


def delete_system_categories(apps, schema_editor):
    Category = apps.get_model("categories", "Category")
    Category.objects.filter(user__isnull=True).delete()


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("categories", "0003_add_family_allowance"),
    ]

    operations = [
        migrations.RunPython(
            delete_system_categories, noop
        ),
    ]