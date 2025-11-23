# apps/advisor/models.py
from django.db import models
from django.conf import settings
import json


class Recommendation(models.Model):
    """AI-generated portfolio recommendations"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recommendations'
    )

    # Allocation stored as JSON: {"Cash": 0.1, "Bonds": 0.2, ...}
    allocation = models.JSONField()

    # Expected metrics
    expected_return = models.FloatField()
    expected_volatility = models.FloatField()
    sharpe_ratio = models.FloatField()

    # User profile at time of recommendation
    user_age = models.IntegerField()
    user_income = models.DecimalField(max_digits=12, decimal_places=2)
    user_risk_tolerance = models.FloatField()
    user_horizon = models.IntegerField()

    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'recommendations'
        ordering = ['-created_at']

    def __str__(self):
        return f"Recommendation for {self.user.username} - {self.created_at.date()}"

    def get_allocation_dict(self):
        """Return allocation as dictionary"""
        return self.allocation


class MarketData(models.Model):
    """Historical market data cache"""

    ticker = models.CharField(max_length=10)
    date = models.DateField()

    open_price = models.DecimalField(max_digits=12, decimal_places=2)
    high_price = models.DecimalField(max_digits=12, decimal_places=2)
    low_price = models.DecimalField(max_digits=12, decimal_places=2)
    close_price = models.DecimalField(max_digits=12, decimal_places=2)
    volume = models.BigIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'market_data'
        unique_together = ['ticker', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.ticker} - {self.date}"


class PortfolioSnapshot(models.Model):
    """Daily portfolio value snapshots for performance tracking"""

    portfolio = models.ForeignKey(
        'portfolio.Portfolio',
        on_delete=models.CASCADE,
        related_name='snapshots'
    )

    date = models.DateField()
    total_value = models.DecimalField(max_digits=12, decimal_places=2)
    cash_balance = models.DecimalField(max_digits=12, decimal_places=2)

    # Store allocation at this point
    allocation_snapshot = models.JSONField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'portfolio_snapshots'
        unique_together = ['portfolio', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.portfolio} - {self.date}"