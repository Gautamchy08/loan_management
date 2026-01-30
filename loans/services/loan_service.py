"""
Loan Service - handles loan operations
"""

from typing import Dict, Any, Optional, List
from datetime import timedelta
from decimal import Decimal
from django.utils import timezone

from loans.models import Customer, Loan
from loans.services.credit_score_service import CreditScoreService
from loans.utils import calculate_emi


class LoanService:
    """Loan business logic"""
    
    @staticmethod
    def create_loan(
        customer_id: int,
        loan_amount: float,
        interest_rate: float,
        tenure: int
    ) -> Dict[str, Any]:
        """Create new loan if eligible"""
        
        # get customer
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return {
                'loan_id': None,
                'customer_id': customer_id,
                'loan_approved': False,
                'message': 'Customer not found',
                'monthly_installment': None
            }
        
        # check eligibility first
        eligibility = CreditScoreService.check_eligibility(
            customer=customer,
            loan_amount=loan_amount,
            interest_rate=interest_rate,
            tenure=tenure
        )
        
        if not eligibility['approval']:
            return {
                'loan_id': None,
                'customer_id': customer_id,
                'loan_approved': False,
                'message': eligibility.get('message', 'Loan not approved'),
                'monthly_installment': None
            }
        
        # use corrected rate if needed
        final_rate = eligibility['corrected_interest_rate']
        emi = eligibility['monthly_installment']
        
        # set dates
        # TODO: maybe use exact months instead of 30 days
        start_date = timezone.now().date()
        end_date = start_date + timedelta(days=tenure * 30)
        
        # create the loan
        loan = Loan.objects.create(
            customer=customer,
            loan_amount=Decimal(str(loan_amount)),
            tenure=tenure,
            interest_rate=Decimal(str(final_rate)),
            monthly_payment=Decimal(str(emi)),
            emis_paid_on_time=0,
            start_date=start_date,
            end_date=end_date
        )
        
        return {
            'loan_id': loan.loan_id,
            'customer_id': customer_id,
            'loan_approved': True,
            'message': 'Loan approved successfully',
            'monthly_installment': emi
        }
    
    @staticmethod
    def get_loan_by_id(loan_id: int) -> Optional[Dict[str, Any]]:
        """Get single loan with customer info"""
        try:
            # select_related joins customer table (optimization)
            loan = Loan.objects.select_related('customer').get(loan_id=loan_id)
        except Loan.DoesNotExist:
            return None
        
        cust = loan.customer
        
        return {
            'loan_id': loan.loan_id,
            'customer': {
                'id': cust.customer_id,
                'first_name': cust.first_name,
                'last_name': cust.last_name,
                'phone_number': cust.phone_number,
                'age': cust.age
            },
            'loan_amount': float(loan.loan_amount),
            'interest_rate': float(loan.interest_rate),
            'monthly_installment': float(loan.monthly_payment),
            'tenure': loan.tenure
        }
    
    @staticmethod
    def get_loans_by_customer(customer_id: int) -> List[Dict[str, Any]]:
        """Get all active loans for a customer"""
        loans = Loan.objects.filter(
            customer_id=customer_id,
            end_date__gte=timezone.now().date()  # only active loans
        )
        
        result = []
        for loan in loans:
            result.append({
                'loan_id': loan.loan_id,
                'loan_amount': float(loan.loan_amount),
                'interest_rate': float(loan.interest_rate),
                'monthly_installment': float(loan.monthly_payment),
                'repayments_left': loan.repayments_left
            })
        
        return result
