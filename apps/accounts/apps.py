from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.accounts'


# ===== FILE: apps/portfolio/models.py =====
from django.db import models
from django.conf import settings
from decimal import Decimal
from django.core.validators import MinValueValidator


class Portfolio(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='portfolio')
    name = models.CharField(max_length=100, default='My Portfolio')
    initial_balance = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    current_balance = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'portfolios'

    def __str__(self):
        return f"{self.user.username}'s Portfolio"

    @property
    def total_return(self):
        if self.initial_balance > 0:
            return ((self.current_balance - self.initial_balance) / self.initial_balance) * 100
        return 0

    @property
    def total_value(self):
        return sum(h.current_value for h in self.holdings.all())


class Asset(models.Model):
    ASSET_TYPE_CHOICES = [('CASH', 'Cash/Money Market'), ('BOND', 'Bonds'), ('STOCK', 'Stocks'), ('ETF', 'ETF'),
                          ('REIT', 'Real Estate'), ('COMMODITY', 'Commodities')]

    ticker = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=200)
    asset_type = models.CharField(max_length=20, choices=ASSET_TYPE_CHOICES)
    description = models.TextField(blank=True)
    risk_level = models.CharField(max_length=50)
    current_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'assets'
        ordering = ['name']

    def __str__(self):
        return f"{self.ticker} - {self.name}"


class Holding(models.Model):
    portfolio = models.ForeignKey(Portfolio, on_delete=models.CASCADE, related_name='holdings')
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=12, decimal_places=4, validators=[MinValueValidator(0)])
    average_purchase_price = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'holdings'
        unique_together = ['portfolio', 'asset']

    def __str__(self):
        return f"{self.portfolio.user.username} - {self.asset.ticker}"

    @property
    def current_value(self):
        if self.asset.current_price:
            return self.quantity * self.asset.current_price
        return self.quantity * self.average_purchase_price

    @property
    def total_return(self):
        cost_basis = self.quantity * self.average_purchase_price
        if cost_basis > 0:
            return ((self.current_value - cost_basis) / cost_basis) * 100
        return 0


class Transaction(models.Model):
    TRANSACTION_TYPE_CHOICES = [('BUY', 'Buy'), ('SELL', 'Sell'), ('DEPOSIT', 'Deposit'), ('WITHDRAWAL', 'Withdrawal'),
                                ('REBALANCE', 'Rebalance')]

    portfolio = models.ForeignKey(Portfolio, on_delete=models.CASCADE, related_name='transactions')
    asset = models.ForeignKey(Asset, on_delete=models.SET_NULL, null=True, blank=True)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    quantity = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'transactions'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.transaction_type} - {self.amount} - {self.created_at.date()}"


class Goal(models.Model):
    GOAL_TYPE_CHOICES = [('RETIREMENT', 'Retirement'), ('HOUSE', 'House Down Payment'), ('EDUCATION', 'Education'),
                         ('EMERGENCY', 'Emergency Fund'), ('VACATION', 'Vacation'), ('OTHER', 'Other')]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='goals')
    goal_type = models.CharField(max_length=20, choices=GOAL_TYPE_CHOICES)
    name = models.CharField(max_length=200)
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    current_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    target_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'goals'
        ordering = ['target_date']

    def __str__(self):
        return f"{self.user.username} - {self.name}"

    @property
    def progress_percentage(self):
        if self.target_amount > 0:
            return min((self.current_amount / self.target_amount) * 100, 100)
        return 0

    @property
    def months_remaining(self):
        from datetime import date
        today = date.today()
        delta = self.target_date - today
        return max(delta.days // 30, 0)

