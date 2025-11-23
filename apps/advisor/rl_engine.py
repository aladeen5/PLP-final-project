import torch
import numpy as np
import pandas as pd
from pathlib import Path


class RLAdvisorEngine:
    def __init__(self, model_path='ml_models/robo_advisor_model.pt'):
        self.model_path = Path(model_path)
        self.asset_classes = ['Cash', 'Bonds', 'US_Stocks', 'Intl_Stocks', 'Emerging', 'REIT', 'Gold']
        # Model loading will be implemented when model is trained

    def get_recommendation(self, user_profile):
        state = self._prepare_state(user_profile)
        allocation = self._generate_allocation(state, user_profile)
        metrics = self._calculate_metrics(allocation)
        return allocation, metrics

    def _prepare_state(self, user_profile):
        state = np.array([
            user_profile['age'] / 100,
            user_profile['income'] / 200000,
            user_profile['risk_tolerance'],
            user_profile['horizon'] / 30
        ], dtype=np.float32)
        return state

    def _generate_allocation(self, state, user_profile):
        # Simple rule-based allocation for now (replace with trained model)
        age = user_profile['age']
        risk = user_profile['risk_tolerance']

        # Age-based bond allocation
        bonds = min(age / 100, 0.5)

        # Risk-adjusted stock allocation
        stocks = (1 - bonds) * risk

        # Distribute remaining
        remaining = 1 - bonds - stocks

        allocation = {
            'Cash': 0.05,
            'Bonds': bonds,
            'US_Stocks': stocks * 0.5,
            'Intl_Stocks': stocks * 0.3,
            'Emerging': stocks * 0.2 if risk > 0.6 else 0,
            'REIT': remaining * 0.5,
            'Gold': remaining * 0.5
        }

        # Normalize to sum to 1
        total = sum(allocation.values())
        allocation = {k: v / total for k, v in allocation.items()}

        return allocation

    def _calculate_metrics(self, allocation):
        risk_levels = {
            'Cash': 0.01, 'Bonds': 0.05, 'US_Stocks': 0.15,
            'Intl_Stocks': 0.18, 'Emerging': 0.22,
            'REIT': 0.16, 'Gold': 0.12
        }

        returns = {
            'Cash': 0.02, 'Bonds': 0.04, 'US_Stocks': 0.10,
            'Intl_Stocks': 0.09, 'Emerging': 0.12,
            'REIT': 0.08, 'Gold': 0.05
        }

        expected_return = sum(allocation[asset] * returns[asset] for asset in allocation)
        expected_volatility = np.sqrt(sum((allocation[asset] * risk_levels[asset]) ** 2 for asset in allocation))
        sharpe_ratio = (expected_return - 0.02) / expected_volatility if expected_volatility > 0 else 0

        return {
            'expected_return': round(expected_return, 4),
            'expected_volatility': round(expected_volatility, 4),
            'sharpe_ratio': round(sharpe_ratio, 4)
        }

    def explain_recommendation(self, allocation, user_profile):
        explanations = []

        age = user_profile['age']
        risk = user_profile['risk_tolerance']
        stock_allocation = allocation['US_Stocks'] + allocation['Intl_Stocks'] + allocation['Emerging']

        if age < 40 and stock_allocation > 0.6:
            explanations.append("Your young age allows for higher stock allocation to maximize long-term growth.")
        elif age > 55 and allocation['Bonds'] > 0.3:
            explanations.append("Increased bond allocation provides stability as you approach retirement.")

        if risk < 0.4:
            explanations.append("Conservative allocation matches your low risk tolerance.")
        elif risk > 0.7:
            explanations.append("Aggressive allocation aligns with your high risk tolerance.")

        diversification = 1 - sum(a ** 2 for a in allocation.values())
        if diversification > 0.7:
            explanations.append("Well-diversified across asset classes to reduce risk.")

        return explanations


def get_portfolio_recommendation(user_profile):
    engine = RLAdvisorEngine()
    return engine.get_recommendation(user_profile)
