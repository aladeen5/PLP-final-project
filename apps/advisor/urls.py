from django.urls import path
from . import views

app_name = 'advisor'

urlpatterns = [
    path('api/recommendation/', views.generate_recommendation_api, name='api_recommendation'),
]
