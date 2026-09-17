from django.urls import path

from .views import CategoryBreakdownView, TrendsView

urlpatterns = [
    path(
        "expense-trends/",
        TrendsView.as_view(),
        name="analytics-trends",
    ),
    path(
        "spending-by-category/",
        CategoryBreakdownView.as_view(),
        name="analytics-by-category",
    ),
]