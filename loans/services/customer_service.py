"""
Customer Service - handles customer registration and retrieval
"""

from typing import Dict, Any, Optional
from decimal import Decimal

from loans.models import Customer
from loans.utils import calculate_approved_limit


class CustomerService:
    """Customer business logic"""
    
    @staticmethod
    def register_customer(data: Dict[str, Any]) -> Customer:
        """Register new customer with calculated credit limit"""
        
        # check required fields
        # TODO: add email validation later
        required = ['first_name', 'last_name', 'phone_number', 'monthly_income']
        for field in required:
            if field not in data or not data[field]:
                raise ValueError(f"Missing: {field}")
        
        # calculate limit: 36 * salary, rounded to nearest lakh
        salary = float(data['monthly_income'])
        limit = calculate_approved_limit(salary)
        
        # create customer
        customer = Customer.objects.create(
            first_name=data['first_name'],
            last_name=data['last_name'],
            age=data.get('age'),
            phone_number=str(data['phone_number']),
            monthly_salary=Decimal(str(salary)),
            approved_limit=Decimal(str(limit))
        )
        
        return customer
    
    @staticmethod
    def get_customer_by_id(customer_id: int) -> Optional[Customer]:
        """Get customer by id, returns None if not found"""
        try:
            return Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return None
    
    @staticmethod
    def get_customer_details(customer_id: int) -> Optional[Dict[str, Any]]:
        """Get customer as dictionary"""
        customer = CustomerService.get_customer_by_id(customer_id)
        if not customer:
            return None
        
        return {
            'customer_id': customer.customer_id,
            'first_name': customer.first_name,
            'last_name': customer.last_name,
            'age': customer.age,
            'phone_number': customer.phone_number,
            'monthly_salary': float(customer.monthly_salary),
            'approved_limit': float(customer.approved_limit),
        }
