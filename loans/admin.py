"""
Django Admin Configuration for Loans App.

Registers Customer and Loan models with the admin site.
"""

from django.contrib import admin
from loans.models import Customer, Loan


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Admin configuration for Customer model."""
    
    list_display = [
        'customer_id',
        'first_name',
        'last_name',
        'phone_number',
        'monthly_salary',
        'approved_limit'
    ]
    list_filter = ['monthly_salary']
    search_fields = ['first_name', 'last_name', 'phone_number']
    ordering = ['customer_id']


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    """Admin configuration for Loan model."""
    
    list_display = [
        'loan_id',
        'customer',
        'loan_amount',
        'tenure',
        'interest_rate',
        'monthly_payment',
        'start_date',
        'end_date'
    ]
    list_filter = ['interest_rate', 'start_date']
    search_fields = ['customer__first_name', 'customer__last_name']
    ordering = ['-start_date']
