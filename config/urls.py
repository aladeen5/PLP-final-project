from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    path('accounts/', include('apps.accounts.urls')),
    path('portfolio/', include('apps.portfolio.urls')),
    path('advisor/', include('apps.advisor.urls')),
    path('api/', include('apps.api.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

handler404 = 'apps.accounts.views.custom_404'
handler500 = 'apps.accounts.views.custom_500'


# ===== FILE: apps/accounts/models.py =====
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator

class User(AbstractUser):
    RISK_TOLERANCE_CHOICES = [
        (0.2, 'Conservative'),
        (0.4, 'Moderately Conservative'),
        (0.6, 'Moderate'),
        (0.8, 'Moderately Aggressive'),
        (1.0, 'Aggressive'),
    ]
    
    date_of_birth = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    annual_income = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)], null=True, blank=True)
    risk_tolerance = models.FloatField(choices=RISK_TOLERANCE_CHOICES, default=0.6)
    investment_horizon = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(50)], null=True, blank=True, help_text="Investment horizon in years")
    preferred_currency = models.CharField(max_length=3, default='USD')
    email_notifications = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
    
    def __str__(self):
        return self.email
    
    @property
    def age(self):
        if self.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        return None