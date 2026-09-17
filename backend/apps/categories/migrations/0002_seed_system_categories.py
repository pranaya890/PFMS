from django.db import migrations

DEFAULT_CATEGORIES = [
    ("income", "Salary", "#22c55e", "salary"),
    ("income", "Business", "#10b981", "briefcase"),
    ("income", "Gift", "#a3e635", "gift"),
    ("income", "Interest", "#84cc16", "percent"),
    ("income", "Other Income", "#65a30d", "more"),
    ("expense", "Food", "#ef4444", "utensils"),
    ("expense", "Transport", "#f97316", "bus"),
    ("expense", "Housing", "#8b5cf6", "home"),
    ("expense", "Utilities", "#06b6d4", "zap"),
    ("expense", "Shopping", "#ec4899", "shopping-cart"),
    ("expense", "Health", "#14b8a6", "heart"),
    ("expense", "Entertainment", "#6366f1", "film"),
    ("expense", "Education", "#0ea5e9", "book"),
    ("expense", "Other Expense", "#94a3b8", "more"),
    ("transfer", "Transfer Fee", "#f59e0b", "arrow-left-right"),
]


def add_default_categories(apps, schema_editor):
    Category = apps.get_model("categories", "Category")
    for category_type, name, color, icon in DEFAULT_CATEGORIES:
        Category.objects.get_or_create(
            user=None,
            category_type=category_type,
            name=name,
            defaults={"color": color, "icon": icon},
        )


def remove_default_categories(apps, schema_editor):
    Category = apps.get_model("categories", "Category")
    Category.objects.filter(user=None).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("categories", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            add_default_categories, remove_default_categories
        ),
    ]