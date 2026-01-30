from django.db import models


class Customer(models.Model):
    """
    Customer model representing a bank customer.
    
    Stores customer personal information and credit-related data.
    The approved_limit is calculated as 36 * monthly_salary (rounded to nearest lakh).
    """
    
    customer_id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    age = models.PositiveIntegerField(null=True, blank=True)
    phone_number = models.CharField(max_length=20)
    monthly_salary = models.DecimalField(max_digits=15, decimal_places=2)
    approved_limit = models.DecimalField(max_digits=15, decimal_places=2)
    
    class Meta:
        db_table = 'customers'
        ordering = ['customer_id']
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} (ID: {self.customer_id})"
    
    @property
    def full_name(self):
        """Returns the customer's full name."""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def current_debt(self):
        """
        Calculate current debt from all active loans.
        Returns the sum of remaining EMIs * monthly_payment for all active loans.
        """
        from .loan import Loan
        from django.utils import timezone
        from django.db.models import Sum, F
        
        today = timezone.now().date()
        active_loans = Loan.objects.filter(
            customer=self,
            end_date__gte=today
        )
        
        total_debt = 0
        for loan in active_loans:
            remaining_emis = loan.tenure - loan.emis_paid_on_time
            total_debt += remaining_emis * float(loan.monthly_payment)
        
        return total_debt
