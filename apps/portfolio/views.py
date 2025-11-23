from django.shortcuts import render

# Create your views here.
# apps/portfolio/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, ListView
from django.http import JsonResponse
from django.db.models import Sum, F
from decimal import Decimal
import json

from .models import Portfolio, Holding, Transaction, Goal
from apps.advisor.models import Recommendation
from apps.advisor.rl_engine import get_portfolio_recommendation


class DashboardView(LoginRequiredMixin, TemplateView):
    """Main dashboard view"""
    template_name = 'portfolio/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Get or create portfolio
        portfolio, created = Portfolio.objects.get_or_create(
            user=user,
            defaults={
                'name': 'My Portfolio',
                'initial_balance': 10000,
                'current_balance': 10000
            }
        )

        # Calculate portfolio metrics
        holdings = portfolio.holdings.all().select_related('asset')
        total_value = sum(h.current_value for h in holdings)
        total_return = portfolio.total_return

        # Get recent transactions
        recent_transactions = portfolio.transactions.all()[:5]

        # Get active goals
        goals = user.goals.all()[:3]

        # Get latest recommendation
        latest_recommendation = user.recommendations.filter(
            is_active=True
        ).first()

        context.update({
            'portfolio': portfolio,
            'holdings': holdings,
            'total_value': total_value,
            'total_return': total_return,
            'recent_transactions': recent_transactions,
            'goals': goals,
            'latest_recommendation': latest_recommendation,
        })

        return context


@login_required
def get_recommendation_view(request):
    """Generate AI recommendation for user"""
    if request.method == 'POST':
        user = request.user
        portfolio = user.portfolio

        # Prepare user profile for RL agent
        user_profile = {
            'age': user.age or 35,
            'income': float(user.annual_income or 60000),
            'risk_tolerance': user.risk_tolerance,
            'horizon': user.investment_horizon or 10
        }

        # Get recommendation from RL engine
        try:
            allocation, metrics = get_portfolio_recommendation(user_profile)

            # Save recommendation
            recommendation = Recommendation.objects.create(
                user=user,
                allocation=allocation,
                expected_return=metrics['expected_return'],
                expected_volatility=metrics['expected_volatility'],
                sharpe_ratio=metrics['sharpe_ratio'],
                user_age=user_profile['age'],
                user_income=user_profile['income'],
                user_risk_tolerance=user_profile['risk_tolerance'],
                user_horizon=user_profile['horizon']
            )

            return JsonResponse({
                'success': True,
                'recommendation': {
                    'id': recommendation.id,
                    'allocation': allocation,
                    'metrics': metrics
                }
            })

        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@login_required
def apply_recommendation_view(request, recommendation_id):
    """Apply a recommendation to user's portfolio"""
    if request.method == 'POST':
        try:
            recommendation = Recommendation.objects.get(
                id=recommendation_id,
                user=request.user
            )

            portfolio = request.user.portfolio
            allocation = recommendation.get_allocation_dict()

            # Calculate target amounts for each asset
            total_value = portfolio.current_balance

            # Here you would implement the logic to:
            # 1. Calculate buy/sell orders
            # 2. Create transactions
            # 3. Update holdings

            # For now, just deactivate old recommendations
            Recommendation.objects.filter(
                user=request.user,
                is_active=True
            ).update(is_active=False)

            recommendation.is_active = True
            recommendation.save()

            return JsonResponse({
                'success': True,
                'message': 'Recommendation applied successfully'
            })

        except Recommendation.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Recommendation not found'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@login_required
def portfolio_performance_view(request):
    """Get portfolio performance data for charts"""
    portfolio = request.user.portfolio
    period = request.GET.get('period', '1M')

    # Get snapshots based on period
    from datetime import datetime, timedelta

    period_map = {
        '1M': 30,
        '3M': 90,
        '6M': 180,
        '1Y': 365,
        'All': None
    }

    days = period_map.get(period)
    snapshots = portfolio.snapshots.all()

    if days:
        start_date = datetime.now().date() - timedelta(days=days)
        snapshots = snapshots.filter(date__gte=start_date)

    # Format data for Chart.js
    data = {
        'labels': [s.date.strftime('%Y-%m-%d') for s in snapshots],
        'values': [float(s.total_value) for s in snapshots]
    }

    return JsonResponse(data)


@login_required
def holdings_detail_view(request, holding_id):
    """Get detailed information about a holding"""
    try:
        holding = Holding.objects.get(
            id=holding_id,
            portfolio__user=request.user
        )

        data = {
            'asset': {
                'ticker': holding.asset.ticker,
                'name': holding.asset.name,
                'type': holding.asset.asset_type,
                'current_price': float(holding.asset.current_price),
            },
            'holding': {
                'quantity': float(holding.quantity),
                'avg_cost': float(holding.average_purchase_price),
                'current_value': float(holding.current_value),
                'total_return': float(holding.total_return),
            }
        }

        return JsonResponse(data)

    except Holding.DoesNotExist:
        return JsonResponse({
            'error': 'Holding not found'
        }, status=404)


# ===== FILE: apps/portfolio/views.py =====
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, ListView
from django.http import JsonResponse
from .models import Portfolio, Holding, Transaction, Goal
from apps.advisor.models import Recommendation
import json


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'portfolio/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        portfolio, created = Portfolio.objects.get_or_create(
            user=user,
            defaults={'name': 'My Portfolio', 'initial_balance': 10000, 'current_balance': 10000}
        )

        holdings = portfolio.holdings.all().select_related('asset')
        total_value = sum(h.current_value for h in holdings)
        total_return = portfolio.total_return
        recent_transactions = portfolio.transactions.all()[:5]
        goals = user.goals.all()[:3]
        latest_recommendation = user.recommendations.filter(is_active=True).first()

        context.update({
            'portfolio': portfolio,
            'holdings': holdings,
            'total_value': total_value,
            'total_return': total_return,
            'recent_transactions': recent_transactions,
            'goals': goals,
            'latest_recommendation': latest_recommendation,
        })

        return context


class HoldingsView(LoginRequiredMixin, TemplateView):
    template_name = 'portfolio/holdings.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        portfolio = self.request.user.portfolio
        context['holdings'] = portfolio.holdings.all().select_related('asset')
        return context


class TransactionsView(LoginRequiredMixin, ListView):
    template_name = 'portfolio/transactions.html'
    context_object_name = 'transactions'
    paginate_by = 20

    def get_queryset(self):
        return self.request.user.portfolio.transactions.all()


class GoalsView(LoginRequiredMixin, TemplateView):
    template_name = 'portfolio/goals.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['goals'] = self.request.user.goals.all()
        return context


from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy


class GoalCreateView(LoginRequiredMixin, CreateView):
    model = Goal
    fields = ['goal_type', 'name', 'target_amount', 'current_amount', 'target_date']
    template_name = 'portfolio/goal_form.html'
    success_url = reverse_lazy('portfolio:goals')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class GoalEditView(LoginRequiredMixin, UpdateView):
    model = Goal
    fields = ['goal_type', 'name', 'target_amount', 'current_amount', 'target_date']
    template_name = 'portfolio/goal_form.html'
    success_url = reverse_lazy('portfolio:goals')


class GoalDeleteView(LoginRequiredMixin, DeleteView):
    model = Goal
    success_url = reverse_lazy('portfolio:goals')


from apps.advisor.rl_engine import get_portfolio_recommendation


@login_required
def get_recommendation_view(request):
    if request.method == 'POST':
        user = request.user
        user_profile = {
            'age': user.age or 35,
            'income': float(user.annual_income or 60000),
            'risk_tolerance': user.risk_tolerance,
            'horizon': user.investment_horizon or 10
        }

        try:
            allocation, metrics = get_portfolio_recommendation(user_profile)

            recommendation = Recommendation.objects.create(
                user=user,
                allocation=allocation,
                expected_return=metrics['expected_return'],
                expected_volatility=metrics['expected_volatility'],
                sharpe_ratio=metrics['sharpe_ratio'],
                user_age=user_profile['age'],
                user_income=user_profile['income'],
                user_risk_tolerance=user_profile['risk_tolerance'],
                user_horizon=user_profile['horizon']
            )

            return JsonResponse({
                'success': True,
                'recommendation': {
                    'id': recommendation.id,
                    'allocation': allocation,
                    'metrics': metrics
                }
            })

        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@login_required
def apply_recommendation_view(request, recommendation_id):
    if request.method == 'POST':
        try:
            recommendation = Recommendation.objects.get(id=recommendation_id, user=request.user)
            Recommendation.objects.filter(user=request.user, is_active=True).update(is_active=False)
            recommendation.is_active = True
            recommendation.save()

            return JsonResponse({'success': True, 'message': 'Recommendation applied successfully'})
        except Recommendation.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Recommendation not found'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@login_required
def portfolio_performance_view(request):
    portfolio = request.user.portfolio
    period = request.GET.get('period', '1M')

    from datetime import datetime, timedelta
    period_map = {'1M': 30, '3M': 90, '6M': 180, '1Y': 365, 'All': None}
    days = period_map.get(period)
    snapshots = portfolio.snapshots.all()

    if days:
        start_date = datetime.now().date() - timedelta(days=days)
        snapshots = snapshots.filter(date__gte=start_date)

    data = {
        'labels': [s.date.strftime('%Y-%m-%d') for s in snapshots],
        'values': [float(s.total_value) for s in snapshots]
    }

    return JsonResponse(data)


@login_required
def portfolio_allocation_view(request):
    portfolio = request.user.portfolio
    holdings = portfolio.holdings.all()

    data = {
        'labels': [h.asset.name for h in holdings],
        'values': [float(h.current_value) for h in holdings]
    }

    return JsonResponse(data)

