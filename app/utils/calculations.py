"""Utility calculations for financial analysis"""

import math


def calculate_debt_to_income_ratio(monthly_income: float, total_monthly_liabilities: float) -> float:
    """Calculate debt-to-income ratio"""
    if monthly_income <= 0:
        return float('inf')
    return total_monthly_liabilities / monthly_income


def calculate_monthly_loan_payment(
    principal: float,
    annual_rate: float = 0.05,
    tenure_months: int = 60
) -> float:
    """Calculate monthly loan payment using standard amortization formula"""
    if tenure_months <= 0 or annual_rate < 0:
        return 0

    monthly_rate = annual_rate / 12
    if monthly_rate == 0:
        return principal / tenure_months

    payment = principal * (monthly_rate * (1 + monthly_rate) ** tenure_months) / \
              ((1 + monthly_rate) ** tenure_months - 1)
    return payment


def calculate_loan_to_value_ratio(loan_amount: float, property_value: float = None) -> float:
    """Calculate LTV ratio if property value is provided"""
    if property_value is None or property_value <= 0:
        return None
    return loan_amount / property_value


def categorize_credit_risk(credit_score: int) -> tuple[str, float]:
    """Categorize credit risk based on score

    Returns: (risk_category, risk_score_0_to_100)
    """
    if credit_score >= 750:
        return "excellent", 10
    elif credit_score >= 670:
        return "good", 25
    elif credit_score >= 580:
        return "fair", 50
    else:
        return "poor", 85


def calculate_income_stability_score(
    employment_years: int,
    income_trend: str = "stable"
) -> float:
    """Calculate income stability score (0-100)

    Args:
        employment_years: Years of employment
        income_trend: 'stable', 'growing', 'declining'

    Returns: Score 0-100
    """
    years_score = min(100, employment_years * 10)

    trend_adjustment = {
        "growing": 10,
        "stable": 0,
        "declining": -20
    }

    return max(0, years_score + trend_adjustment.get(income_trend, 0))


def calculate_risk_score(
    credit_score_risk: float,
    dti_ratio: float,
    loan_amount_factor: float = 0.0,
    employment_risk: float = 0.0
) -> float:
    """Calculate overall financial risk score (0-100)

    Weighted combination of various risk factors
    """
    weights = {
        'credit': 0.40,
        'dti': 0.35,
        'loan_amount': 0.15,
        'employment': 0.10
    }

    # DTI risk calculation
    if dti_ratio < 0.35:
        dti_risk = 10
    elif dti_ratio < 0.50:
        dti_risk = 25
    elif dti_ratio < 1.0:
        dti_risk = 50
    else:
        dti_risk = 85

    overall_risk = (
        weights['credit'] * credit_score_risk +
        weights['dti'] * dti_risk +
        weights['loan_amount'] * loan_amount_factor +
        weights['employment'] * employment_risk
    )

    return min(100, max(0, overall_risk))


def calculate_confidence_score(
    decision_factors: list[dict],
    has_anomalies: bool = False
) -> float:
    """Calculate confidence score for the decision (0-1)

    Args:
        decision_factors: List of factors with their confidence scores
        has_anomalies: Whether anomalies were detected

    Returns: Confidence score 0-1
    """
    if not decision_factors:
        return 0.5

    factor_scores = [f.get('confidence', 0.5) for f in decision_factors]
    base_confidence = sum(factor_scores) / len(factor_scores)

    anomaly_penalty = 0.2 if has_anomalies else 0.0

    return max(0, min(1, base_confidence - anomaly_penalty))
