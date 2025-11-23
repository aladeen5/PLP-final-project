from django.contrib import admin
from .models import Portfolio, Asset, Holding, Transaction, Goal


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ['user', 'name', 'initial_balance', 'current_balance', 'total_return_display', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'user__email', 'name']
    readonly_fields = ['created_at', 'updated_at', 'total_return_display']

    def total_return_display(self, obj):
        return f"{obj.total_return:.2f}%"

    total_return_display.short_description = 'Total Return'


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ['ticker', 'name', 'asset_type', 'risk_level', 'current_price', 'last_updated']
    list_filter = ['asset_type', 'risk_level']
    search_fields = ['ticker', 'name']
    readonly_fields = ['last_updated']


@admin.register(Holding)
class HoldingAdmin(admin.ModelAdmin):
    list_display = ['portfolio', 'asset', 'quantity', 'average_purchase_price', 'current_value_display',
                    'return_display']
    list_filter = ['asset__asset_type', 'created_at']
    search_fields = ['portfolio__user__username', 'asset__ticker']
    readonly_fields = ['created_at', 'updated_at', 'current_value_display', 'return_display']

    def current_value_display(self, obj):
        return f"${obj.current_value:,.2f}"

    current_value_display.short_description = 'Current Value'

    def return_display(self, obj):
        return f"{obj.total_return:.2f}%"

    return_display.short_description = 'Return'


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['portfolio', 'transaction_type', 'asset', 'quantity', 'price', 'amount', 'created_at']
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['portfolio__user__username', 'asset__ticker']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ['user', 'name', 'goal_type', 'target_amount', 'current_amount', 'progress_display', 'target_date']
    list_filter = ['goal_type', 'target_date']
    search_fields = ['user__username', 'name']
    readonly_fields = ['created_at', 'updated_at', 'progress_display']

    def progress_display(self, obj):
        return f"{obj.progress_percentage:.1f}%"

    progress_display.short_description = 'Progress'
