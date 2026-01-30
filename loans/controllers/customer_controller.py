"""
Customer Controller - API endpoints for customer operations.

This controller handles HTTP requests and delegates business logic
to the CustomerService.
"""

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from loans.services import CustomerService
from loans.serializers import (
    CustomerRegistrationSerializer,
    CustomerResponseSerializer
)


@api_view(['POST'])
def register(request):
    """
    Register a new customer.
    
    POST /api/register
    
    Request Body:
        - first_name (str): First name of customer
        - last_name (str): Last name of customer
        - age (int, optional): Age of customer
        - monthly_income (float): Monthly income of individual
        - phone_number (str): Phone number
    
    Response:
        - customer_id (int): ID of customer
        - name (str): Name of customer
        - age (int): Age of customer
        - monthly_income (float): Monthly income of individual
        - approved_limit (int): Approved credit limit
        - phone_number (str): Phone number
    """
    # Validate request data
    serializer = CustomerRegistrationSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Create customer using service
        customer = CustomerService.register_customer(serializer.validated_data)
        
        # Prepare response
        response_data = {
            'customer_id': customer.customer_id,
            'name': customer.full_name,
            'age': customer.age,
            'monthly_income': float(customer.monthly_salary),
            'approved_limit': int(customer.approved_limit),
            'phone_number': customer.phone_number
        }
        
        return Response(response_data, status=status.HTTP_201_CREATED)
    
    except ValueError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {'error': 'Internal server error'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class CustomerController:
    """Class-based controller for customer operations."""
    
    @staticmethod
    def register(request):
        """Wrapper for register function."""
        return register(request)
