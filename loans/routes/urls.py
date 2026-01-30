"""
URL Configuration for the loans app.

Maps URL patterns to controller functions.
"""

from django.urls import path

from loans.controllers.customer_controller import register
from loans.controllers.loan_controller import (
    check_eligibility,
    create_loan,
    view_loan,
    view_loans
)

app_name = 'loans'

urlpatterns = [
    # Customer endpoints
    path('register', register, name='register'),
    
    # Loan endpoints
    path('check-eligibility', check_eligibility, name='check-eligibility'),
    path('create-loan', create_loan, name='create-loan'),
    path('view-loan/<int:loan_id>', view_loan, name='view-loan'),
    path('view-loans/<int:customer_id>', view_loans, name='view-loans'),
]
