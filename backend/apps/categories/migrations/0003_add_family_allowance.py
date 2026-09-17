from django.db import migrations

FAMILY_ALLOWANCE = {
    "category_type": "income",
    "name": "Family Allowance",
    "color": "#eab308",
    "icon": "home",
}


def add_family_allowance(apps, schema_editor):
    Category = apps.get_model("categories", "Category")
    Category.objects.get_or_create(
        user=None,
        category_type=FAMILY_ALLOWANCE["category_type"],
        name=FAMILY_ALLOWANCE["name"],
        defaults={"color": FAMILY_ALLOWANCE["color"], "icon": FAMILY_ALLOWANCE["icon"]},
    )


def remove_family_allowance(apps, schema_editor):
    Category = apps.get_model("categories", "Category")
    Category.objects.filter(
        user=None,
        category_type=FAMILY_ALLOWANCE["category_type"],
        name=FAMILY_ALLOWANCE["name"],
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("categories", "0002_seed_system_categories"),
    ]

    operations = [
        migrations.RunPython(
            add_family_allowance, remove_family_allowance
        ),
    ]