from rest_framework import serializers


class RecentIncomeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    source = serializers.CharField()
    date = serializers.DateField()
    category__name = serializers.CharField()
    asset__name = serializers.CharField()


class RecentExpenseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    date = serializers.DateField()
    category__name = serializers.CharField()
    asset__name = serializers.CharField()


class RecentTransferSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    date = serializers.DateField()
    from_asset__name = serializers.CharField()
    to_asset__name = serializers.CharField()


class CategoryTotalSerializer(serializers.Serializer):
    category__name = serializers.CharField()
    category__color = serializers.CharField()
    total = serializers.CharField()


class AssetSummarySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    asset_type = serializers.CharField()
    currency = serializers.CharField()
    balance = serializers.CharField()


class DashboardSummarySerializer(serializers.Serializer):
    total_balance = serializers.CharField()
    month_income = serializers.CharField()
    month_expense = serializers.CharField()
    month_transfer = serializers.CharField()
    month_savings = serializers.CharField()
    expense_by_category = CategoryTotalSerializer(many=True)
    recent_income = RecentIncomeSerializer(many=True)
    recent_expense = RecentExpenseSerializer(many=True)
    recent_transfer = RecentTransferSerializer(many=True)
    assets = AssetSummarySerializer(many=True)