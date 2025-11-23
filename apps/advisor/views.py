# apps/advisor/views.py
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from .rl_engine import RLAdvisorEngine
from .data_collector import fetch_market_data
import json


@login_required
@require_http_methods(["POST"])
def generate_recommendation_api(request):
    """API endpoint to generate recommendation"""
    try:
        # Parse request body
        data = json.loads(request.body)

        user_profile = {
            'age': data.get('age', request.user.age or 35),
            'income': data.get('income', float(request.user.annual_income or 60000)),
            'risk_tolerance': data.get('risk_tolerance', request.user.risk_tolerance),
            'horizon': data.get('horizon', request.user.investment_horizon or 10)
        }

        # Initialize RL engine
        engine = RLAdvisorEngine()

        # Generate recommendation
        allocation, metrics = engine.get_recommendation(user_profile)

        return JsonResponse({
            'success': True,
            'allocation': allocation,
            'metrics': metrics,
            'explanation': engine.explain_recommendation(allocation, user_profile)
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def market_data_api(request):
    """API endpoint to get latest market data"""
    try:
        tickers = request.GET.get('tickers', 'SPY,AGG,EFA').split(',')
        data = fetch_market_data(tickers)

        return JsonResponse({
            'success': True,
            'data': data
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
@require_http_methods(["GET"])
def backtest_api(request):
    """API endpoint for backtesting recommendations"""
    try:
        recommendation_id = request.GET.get('recommendation_id')

        # Implement backtesting logic here
        # This would show how the recommendation would have performed historically

        return JsonResponse({
            'success': True,
            'results': {
                'annual_return': 12.5,
                'volatility': 15.2,
                'sharpe_ratio': 0.82,
                'max_drawdown': -18.3
            }
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)