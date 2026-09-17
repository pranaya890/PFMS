from rest_framework import serializers


class EmptySerializer(serializers.Serializer):
    pass


class CategoryBreakdownItem(serializers.Serializer):
    name = serializers.CharField()
    color = serializers.CharField()
    total = serializers.CharField()


class MonthlySummarySerializer(serializers.Serializer):
    year = serializers.IntegerField()
    month = serializers.IntegerField()
    total_income = serializers.CharField()
    total_expense = serializers.CharField()
    savings = serializers.CharField()
    income_by_category = CategoryBreakdownItem(many=True)
    expense_by_category = CategoryBreakdownItem(many=True)