"""
Utility functions for financial calculations.

This module contains helper functions for EMI calculation using
compound interest formula and other financial utilities.
"""

from decimal import Decimal, ROUND_HALF_UP
import math


def calculate_emi(principal: float, annual_rate: float, tenure_months: int) -> float:
    """
    Calculate EMI using compound interest formula.
    
    Formula: EMI = P × r × (1 + r)^n / ((1 + r)^n - 1)
    
    Args:
        principal: Loan amount (P)
        annual_rate: Annual interest rate in percentage (e.g., 12 for 12%)
        tenure_months: Number of months (n)
    
    Returns:
        Monthly EMI amount
    
    Example:
        >>> calculate_emi(100000, 12, 12)
        8884.88
    """
    if principal <= 0 or tenure_months <= 0:
        return 0.0
    
    if annual_rate <= 0:
        # Simple division if no interest
        return round(principal / tenure_months, 2)
    
    # Convert annual rate to monthly rate (decimal)
    monthly_rate = (annual_rate / 12) / 100
    
    # Calculate EMI using compound interest formula
    # EMI = P × r × (1 + r)^n / ((1 + r)^n - 1)
    power_factor = math.pow(1 + monthly_rate, tenure_months)
    emi = principal * monthly_rate * power_factor / (power_factor - 1)
    
    return round(emi, 2)


def round_to_nearest_lakh(amount: float) -> int:
    """
    Round an amount to the nearest lakh (100,000).
    
    Args:
        amount: The amount to round
    
    Returns:
        Amount rounded to nearest lakh
    
    Example:
        >>> round_to_nearest_lakh(3650000)
        3700000
        >>> round_to_nearest_lakh(3640000)
        3600000
    """
    lakh = 100000
    return int(round(amount / lakh) * lakh)


def calculate_approved_limit(monthly_salary: float) -> int:
    """
    Calculate approved credit limit based on monthly salary.
    
    Formula: approved_limit = 36 × monthly_salary (rounded to nearest lakh)
    
    Args:
        monthly_salary: Customer's monthly income
    
    Returns:
        Approved credit limit
    
    Example:
        >>> calculate_approved_limit(50000)
        1800000
    """
    raw_limit = 36 * monthly_salary
    return round_to_nearest_lakh(raw_limit)


def calculate_total_current_emis(loans: list) -> float:
    """
    Calculate sum of all current EMIs from active loans.
    
    Args:
        loans: List of loan objects with monthly_payment attribute
    
    Returns:
        Total monthly EMI obligation
    """
    return sum(float(loan.monthly_payment) for loan in loans if loan.is_active)
