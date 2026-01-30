"""
Loan Controller - API endpoints for loan operations.

This controller handles HTTP requests and delegates business logic
to the LoanService and CreditScoreService.
"""

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from loans.services import LoanService, CreditScoreService, CustomerService
from loans.serializers import (
    CheckEligibilitySerializer,
    EligibilityResponseSerializer,
    CreateLoanSerializer,
    CreateLoanResponseSerializer,
    LoanDetailSerializer,
    LoanListSerializer
)


@api_view(['POST'])
def check_eligibility(request):
    """
    Check loan eligibility based on credit score.
    
    POST /api/check-eligibility
    
    Request Body:
        - customer_id (int): ID of customer
        - loan_amount (float): Requested loan amount
        - interest_rate (float): Interest rate on loan
        - tenure (int): Tenure of loan in months
    
    Response:
        - customer_id (int): ID of customer
        - approval (bool): Can loan be approved
        - interest_rate (float): Interest rate on loan
        - corrected_interest_rate (float): Corrected interest rate
        - tenure (int): Tenure of loan
        - monthly_installment (float): Monthly EMI
    """
    # Validate request data
    serializer = CheckEligibilitySerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    data = serializer.validated_data
    
    # Get customer
    customer = CustomerService.get_customer_by_id(data['customer_id'])
    if not customer:
        return Response(
            {'error': 'Customer not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    try:
        # Check eligibility using service
        result = CreditScoreService.check_eligibility(
            customer=customer,
            loan_amount=float(data['loan_amount']),
            interest_rate=float(data['interest_rate']),
            tenure=data['tenure']
        )
        
        # Prepare response (exclude credit_score and message for this endpoint)
        response_data = {
            'customer_id': result['customer_id'],
            'approval': result['approval'],
            'interest_rate': result['interest_rate'],
            'corrected_interest_rate': result['corrected_interest_rate'],
            'tenure': result['tenure'],
            'monthly_installment': result['monthly_installment']
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {'error': 'Internal server error'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def create_loan(request):
    """
    Process and create a new loan based on eligibility.
    
    POST /api/create-loan
    
    Request Body:
        - customer_id (int): ID of customer
        - loan_amount (float): Requested loan amount
        - interest_rate (float): Interest rate on loan
        - tenure (int): Tenure of loan in months
    
    Response:
        - loan_id (int|null): ID of approved loan, null otherwise
        - customer_id (int): ID of customer
        - loan_approved (bool): Is the loan approved
        - message (str): Appropriate message if loan is not approved
        - monthly_installment (float|null): Monthly EMI
    """
    # Validate request data
    serializer = CreateLoanSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    data = serializer.validated_data
    
    try:
        # Create loan using service
        result = LoanService.create_loan(
            customer_id=data['customer_id'],
            loan_amount=float(data['loan_amount']),
            interest_rate=float(data['interest_rate']),
            tenure=data['tenure']
        )
        
        response_status = status.HTTP_201_CREATED if result['loan_approved'] else status.HTTP_200_OK
        return Response(result, status=response_status)
    
    except Exception as e:
        return Response(
            {'error': 'Internal server error'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def view_loan(request, loan_id):
    """
    View loan details and customer details.
    
    GET /api/view-loan/<loan_id>
    
    Response:
        - loan_id (int): ID of approved loan
        - customer (object): Customer details (id, first_name, last_name, phone_number, age)
        - loan_amount (float): Loan amount
        - interest_rate (float): Interest rate
        - monthly_installment (float): Monthly EMI
        - tenure (int): Tenure of loan
    """
    try:
        result = LoanService.get_loan_by_id(loan_id)
        
        if not result:
            return Response(
                {'error': 'Loan not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        return Response(result, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {'error': 'Internal server error'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def view_loans(request, customer_id):
    """
    View all current loan details by customer ID.
    
    GET /api/view-loans/<customer_id>
    
    Response: List of loan items, each containing:
        - loan_id (int): ID of approved loan
        - loan_amount (float): Loan amount
        - interest_rate (float): Interest rate
        - monthly_installment (float): Monthly EMI
        - repayments_left (int): Number of EMIs left
    """
    # Check if customer exists
    customer = CustomerService.get_customer_by_id(customer_id)
    if not customer:
        return Response(
            {'error': 'Customer not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    try:
        result = LoanService.get_loans_by_customer(customer_id)
        return Response(result, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {'error': 'Internal server error'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class LoanController:
    """Class-based controller for loan operations."""
    
    @staticmethod
    def check_eligibility(request):
        return check_eligibility(request)
    
    @staticmethod
    def create_loan(request):
        return create_loan(request)
    
    @staticmethod
    def view_loan(request, loan_id):
        return view_loan(request, loan_id)
    
    @staticmethod
    def view_loans(request, customer_id):
        return view_loans(request, customer_id)
