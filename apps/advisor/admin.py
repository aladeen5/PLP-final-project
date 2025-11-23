from django.contrib import admin
from .models import Recommendation, MarketData, PortfolioSnapshot

@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ['user', 'expected_return', 'expected_volatility', 'sharpe_ratio', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user__username']
    readonly_fields = ['created_at']

@admin.register(MarketData)
class MarketDataAdmin(admin.ModelAdmin):
    list_display = ['ticker', 'date', 'close_price', 'volume']
    list_filter = ['ticker', 'date']
    search_fields = ['ticker']
    date_hierarchy = 'date'

@admin.register(PortfolioSnapshot)
class PortfolioSnapshotAdmin(admin.ModelAdmin):
    list_display = ['portfolio', 'date', 'total_value']
    list_filter = ['date']
    date_hierarchy = 'date'
