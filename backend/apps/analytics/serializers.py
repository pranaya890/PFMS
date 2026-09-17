from rest_framework import serializers


class MonthSeriesItem(serializers.Serializer):
    year = serializers.IntegerField()
    month = serializers.IntegerField()
    income = serializers.CharField()
    expense = serializers.CharField()
    savings_rate = serializers.FloatField()


class TrendsSerializer(serializers.Serializer):
    months = MonthSeriesItem(many=True)


class BreakdownItem(serializers.Serializer):
    category__name = serializers.CharField()
    total = serializers.CharField()
    share = serializers.FloatField()


class CategoryBreakdownSerializer(serializers.Serializer):
    type = serializers.CharField()
    start = serializers.DateField()
    end = serializers.DateField()
    grand_total = serializers.CharField()
    breakdown = BreakdownItem(many=True)