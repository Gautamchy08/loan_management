"""
Custom Exception Handlers for the API.

Provides consistent error response format across all endpoints.
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Custom exception handler for consistent API error responses.
    
    Returns errors in the format:
    {
        "error": "Error message",
        "detail": "Additional details (optional)"
    }
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    if response is not None:
        # Customize the response format
        custom_response_data = {
            'error': str(exc),
        }
        
        if hasattr(response, 'data'):
            if isinstance(response.data, dict):
                if 'detail' in response.data:
                    custom_response_data['error'] = response.data['detail']
                else:
                    custom_response_data['details'] = response.data
            elif isinstance(response.data, list):
                custom_response_data['details'] = response.data
        
        response.data = custom_response_data
    
    return response


class APIException(Exception):
    """Base exception for API errors."""
    
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "An error occurred"
    
    def __init__(self, message=None, status_code=None):
        self.message = message or self.default_message
        if status_code:
            self.status_code = status_code
        super().__init__(self.message)


class CustomerNotFoundException(APIException):
    """Exception raised when customer is not found."""
    
    status_code = status.HTTP_404_NOT_FOUND
    default_message = "Customer not found"


class LoanNotFoundException(APIException):
    """Exception raised when loan is not found."""
    
    status_code = status.HTTP_404_NOT_FOUND
    default_message = "Loan not found"


class ValidationException(APIException):
    """Exception raised for validation errors."""
    
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Validation error"


class LoanNotApprovedException(APIException):
    """Exception raised when loan cannot be approved."""
    
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Loan not approved"
