from .customer_serializer import (
    CustomerRegistrationSerializer,
    CustomerResponseSerializer
)
from .loan_serializer import (
    LoanSerializer,
    LoanDetailSerializer,
    LoanListSerializer,
    CheckEligibilitySerializer,
    EligibilityResponseSerializer,
    CreateLoanSerializer,
    CreateLoanResponseSerializer
)

__all__ = [
    'CustomerRegistrationSerializer',
    'CustomerResponseSerializer',
    'LoanSerializer',
    'LoanDetailSerializer',
    'LoanListSerializer',
    'CheckEligibilitySerializer',
    'EligibilityResponseSerializer',
    'CreateLoanSerializer',
    'CreateLoanResponseSerializer'
]
