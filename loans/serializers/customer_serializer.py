"""
Customer Serializers - Request/Response validation for customer endpoints.
"""

from rest_framework import serializers


class CustomerRegistrationSerializer(serializers.Serializer):
    """Serializer for customer registration request."""
    
    first_name = serializers.CharField(
        max_length=100,
        help_text="First name of customer"
    )
    last_name = serializers.CharField(
        max_length=100,
        help_text="Last name of customer"
    )
    age = serializers.IntegerField(
        min_value=18,
        max_value=100,
        required=False,
        help_text="Age of customer"
    )
    monthly_income = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=0,
        help_text="Monthly income of individual"
    )
    phone_number = serializers.CharField(
        max_length=20,
        help_text="Phone number"
    )
    
    def validate_phone_number(self, value):
        """Validate phone number format."""
        # Remove any non-digit characters for validation
        digits = ''.join(filter(str.isdigit, value))
        if len(digits) < 10:
            raise serializers.ValidationError(
                "Phone number must have at least 10 digits"
            )
        return value


class CustomerResponseSerializer(serializers.Serializer):
    """Serializer for customer registration response."""
    
    customer_id = serializers.IntegerField(help_text="ID of customer")
    name = serializers.CharField(help_text="Name of customer")
    age = serializers.IntegerField(
        allow_null=True,
        help_text="Age of customer"
    )
    monthly_income = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Monthly income of individual"
    )
    approved_limit = serializers.IntegerField(
        help_text="Approved credit limit"
    )
    phone_number = serializers.CharField(help_text="Phone number")
