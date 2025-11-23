from django.urls import path
from . import views

app_name = 'portfolio'

urlpatterns = [
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('holdings/', views.HoldingsView.as_view(), name='holdings'),
    path('transactions/', views.TransactionsView.as_view(), name='transactions'),
    path('goals/', views.GoalsView.as_view(), name='goals'),
    path('goals/create/', views.GoalCreateView.as_view(), name='goal_create'),
    path('goals/<int:pk>/edit/', views.GoalEditView.as_view(), name='goal_edit'),
    path('goals/<int:pk>/delete/', views.GoalDeleteView.as_view(), name='goal_delete'),

    # API endpoints
    path('api/performance/', views.portfolio_performance_view, name='api_performance'),
    path('api/allocation/', views.portfolio_allocation_view, name='api_allocation'),
    path('api/get-recommendation/', views.get_recommendation_view, name='api_get_recommendation'),
    path('api/apply-recommendation/<int:recommendation_id>/', views.apply_recommendation_view,
         name='api_apply_recommendation'),
]
