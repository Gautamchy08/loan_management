"""
Loan Serializers - Request/Response validation for loan endpoints.
"""

from rest_framework import serializers


class CheckEligibilitySerializer(serializers.Serializer):
    """Serializer for check-eligibility request."""
    
    customer_id = serializers.IntegerField(
        help_text="ID of customer"
    )
    loan_amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=0,
        help_text="Requested loan amount"
    )
    interest_rate = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        min_value=0,
        max_value=100,
        help_text="Interest rate on loan"
    )
    tenure = serializers.IntegerField(
        min_value=1,
        max_value=360,
        help_text="Tenure of loan in months"
    )


class EligibilityResponseSerializer(serializers.Serializer):
    """Serializer for check-eligibility response."""
    
    customer_id = serializers.IntegerField(help_text="ID of customer")
    approval = serializers.BooleanField(help_text="Can loan be approved")
    interest_rate = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Interest rate on loan"
    )
    corrected_interest_rate = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Corrected interest rate based on credit rating"
    )
    tenure = serializers.IntegerField(help_text="Tenure of loan")
    monthly_installment = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Monthly installment to be paid as repayment"
    )


class CreateLoanSerializer(serializers.Serializer):
    """Serializer for create-loan request."""
    
    customer_id = serializers.IntegerField(
        help_text="ID of customer"
    )
    loan_amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=0,
        help_text="Requested loan amount"
    )
    interest_rate = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        min_value=0,
        max_value=100,
        help_text="Interest rate on loan"
    )
    tenure = serializers.IntegerField(
        min_value=1,
        max_value=360,
        help_text="Tenure of loan in months"
    )


class CreateLoanResponseSerializer(serializers.Serializer):
    """Serializer for create-loan response."""
    
    loan_id = serializers.IntegerField(
        allow_null=True,
        help_text="ID of approved loan, null otherwise"
    )
    customer_id = serializers.IntegerField(help_text="ID of customer")
    loan_approved = serializers.BooleanField(help_text="Is the loan approved")
    message = serializers.CharField(
        allow_blank=True,
        help_text="Appropriate message if loan is not approved"
    )
    monthly_installment = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        allow_null=True,
        help_text="Monthly installment to be paid as repayment"
    )


class CustomerInfoSerializer(serializers.Serializer):
    """Serializer for customer info within loan details."""
    
    id = serializers.IntegerField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    phone_number = serializers.CharField()
    age = serializers.IntegerField(allow_null=True)


class LoanDetailSerializer(serializers.Serializer):
    """Serializer for view-loan response."""
    
    loan_id = serializers.IntegerField(help_text="ID of approved loan")
    customer = CustomerInfoSerializer(help_text="Customer details")
    loan_amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Loan amount"
    )
    interest_rate = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Interest rate of the approved loan"
    )
    monthly_installment = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Monthly installment to be paid as repayment"
    )
    tenure = serializers.IntegerField(help_text="Tenure of loan")


class LoanListSerializer(serializers.Serializer):
    """Serializer for view-loans response (individual loan item)."""
    
    loan_id = serializers.IntegerField(help_text="ID of approved loan")
    loan_amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Loan amount"
    )
    interest_rate = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Interest rate of the approved loan"
    )
    monthly_installment = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Monthly installment to be paid as repayment"
    )
    repayments_left = serializers.IntegerField(
        help_text="Number of EMIs left"
    )


class LoanSerializer(serializers.Serializer):
    """Generic loan serializer."""
    
    loan_id = serializers.IntegerField()
    customer_id = serializers.IntegerField()
    loan_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    tenure = serializers.IntegerField()
    interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    monthly_payment = serializers.DecimalField(max_digits=15, decimal_places=2)
    emis_paid_on_time = serializers.IntegerField()
    start_date = serializers.DateField()
    end_date = serializers.DateField()
