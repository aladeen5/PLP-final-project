from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
    """Extended user model with investment profile"""

    RISK_TOLERANCE_CHOICES = [
        (0.2, 'Conservative'),
        (0.4, 'Moderately Conservative'),
        (0.6, 'Moderate'),
        (0.8, 'Moderately Aggressive'),
        (1.0, 'Aggressive'),
    ]

    # Personal Information
    date_of_birth = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)

    # Financial Profile
    annual_income = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        null=True,
        blank=True
    )

    risk_tolerance = models.FloatField(
        choices=RISK_TOLERANCE_CHOICES,
        default=0.6
    )

    investment_horizon = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(50)],
        help_text="Investment horizon in years",
        null=True,
        blank=True
    )

    # Preferences
    preferred_currency = models.CharField(max_length=3, default='USD')
    email_notifications = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.email

    @property
    def age(self):
        """Calculate user's age"""
        if self.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - self.date_of_birth.year - (
                    (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None