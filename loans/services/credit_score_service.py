"""
Credit Score Service
Handles credit score calculation and loan eligibility checking
"""

from typing import Dict, Any
from datetime import datetime
from decimal import Decimal
from django.utils import timezone
from django.db.models import Sum

from loans.models import Customer, Loan
from loans.utils import calculate_emi


class CreditScoreService:
    """Credit score and eligibility logic"""
    
    # thresholds
    EXCELLENT_SCORE = 50
    GOOD_SCORE = 30
    FAIR_SCORE = 10
    
    MIN_RATE_FOR_GOOD = 12
    MIN_RATE_FOR_FAIR = 16
    MAX_EMI_TO_SALARY_RATIO = 0.5
    
    @staticmethod
    def calculate_credit_score(customer: Customer) -> int:
        """
        Calculate credit score (0-100) based on:
        - past loans paid on time
        - number of loans
        - current year activity
        - loan volume vs approved limit
        """
        loans = Loan.objects.filter(customer=customer)
        
        if not loans.exists():
            return 50  # no history, give default score
        
        # if current loans > approved limit, score = 0
        active_loans = loans.filter(end_date__gte=timezone.now().date())
        total_current = active_loans.aggregate(total=Sum('loan_amount'))['total'] or 0
        
        if total_current > customer.approved_limit:
            return 0
        
        score = 0
        
        # part 1: on-time payments (max 30)
        total_emis = sum(loan.tenure for loan in loans)
        paid_on_time = sum(loan.emis_paid_on_time for loan in loans)
        
        if total_emis > 0:
            ratio = paid_on_time / total_emis
            score += int(ratio * 30)
        
        # part 2: loan count (max 20)
        count = loans.count()
        if count >= 5:
            score += 20
        elif count >= 3:
            score += 15
        elif count >= 1:
            score += 10
        
        # part 3: current year activity (max 25)
        current_year = timezone.now().year
        this_year = loans.filter(start_date__year=current_year).count()
        
        if this_year == 0:
            score += 25
        elif this_year <= 2:
            score += 20
        elif this_year <= 4:
            score += 10
        else:
            score += 5
        
        # part 4: utilization (max 25)
        total_volume = loans.aggregate(total=Sum('loan_amount'))['total'] or 0
        limit = float(customer.approved_limit)
        
        if limit > 0:
            util = float(total_volume) / limit
            if util <= 0.3:
                score += 25
            elif util <= 0.5:
                score += 20
            elif util <= 0.7:
                score += 15
            elif util <= 1.0:
                score += 10
        
        return min(score, 100)
    
    @staticmethod
    def check_eligibility(
        customer: Customer,
        loan_amount: float,
        interest_rate: float,
        tenure: int
    ) -> Dict[str, Any]:
        """
        Check if loan can be approved based on credit score
        
        Rules:
        - score > 50: approve
        - score 30-50: approve if rate > 12%
        - score 10-30: approve if rate > 16%
        - score <= 10: reject
        - EMIs > 50% salary: reject
        """
        credit_score = CreditScoreService.calculate_credit_score(customer)
        
        # calculate emi for new loan
        emi = calculate_emi(loan_amount, interest_rate, tenure)
        
        # get current emi obligations
        active = Loan.objects.filter(
            customer=customer,
            end_date__gte=timezone.now().date()
        )
        current_emis = sum(float(loan.monthly_payment) for loan in active)
        
        total_emis = current_emis + emi
        salary = float(customer.monthly_salary)
        
        approval = False
        corrected_rate = interest_rate
        msg = ""
        
        # check emi limit first
        if total_emis > (salary * CreditScoreService.MAX_EMI_TO_SALARY_RATIO):
            approval = False
            msg = "EMIs exceed 50% of salary"
        elif credit_score > CreditScoreService.EXCELLENT_SCORE:
            approval = True
        elif credit_score > CreditScoreService.GOOD_SCORE:
            if interest_rate > CreditScoreService.MIN_RATE_FOR_GOOD:
                approval = True
            else:
                approval = True
                corrected_rate = CreditScoreService.MIN_RATE_FOR_GOOD
        elif credit_score > CreditScoreService.FAIR_SCORE:
            if interest_rate > CreditScoreService.MIN_RATE_FOR_FAIR:
                approval = True
            else:
                approval = True
                corrected_rate = CreditScoreService.MIN_RATE_FOR_FAIR
        else:
            approval = False
            msg = "Credit score too low"
        
        # recalculate if rate changed
        if corrected_rate != interest_rate:
            emi = calculate_emi(loan_amount, corrected_rate, tenure)
        
        return {
            'customer_id': customer.customer_id,
            'approval': approval,
            'interest_rate': interest_rate,
            'corrected_interest_rate': corrected_rate,
            'tenure': tenure,
            'monthly_installment': emi,
            'credit_score': credit_score,
            'message': msg
        }
