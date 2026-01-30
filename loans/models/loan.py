from django.db import models
from django.utils import timezone


class Loan(models.Model):
    """
    Loan model representing a loan taken by a customer.
    
    Tracks loan details including amount, tenure, interest rate,
    and payment history.
    """
    
    loan_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(
        'Customer',
        on_delete=models.CASCADE,
        related_name='loans'
    )
    loan_amount = models.DecimalField(max_digits=15, decimal_places=2)
    tenure = models.PositiveIntegerField(help_text="Loan tenure in months")
    interest_rate = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        help_text="Annual interest rate in percentage"
    )
    monthly_payment = models.DecimalField(
        max_digits=15, 
        decimal_places=2,
        help_text="Monthly EMI amount"
    )
    emis_paid_on_time = models.PositiveIntegerField(default=0)
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField()
    
    class Meta:
        db_table = 'loans'
        ordering = ['-start_date']
        verbose_name = 'Loan'
        verbose_name_plural = 'Loans'
    
    def __str__(self):
        return f"Loan {self.loan_id} - Customer {self.customer_id} - ₹{self.loan_amount}"
    
    @property
    def is_active(self):
        """Check if the loan is currently active."""
        return self.end_date >= timezone.now().date()
    
    @property
    def repayments_left(self):
        """Calculate remaining number of EMIs."""
        return max(0, self.tenure - self.emis_paid_on_time)
    
    @property
    def total_amount_paid(self):
        """Calculate total amount already paid."""
        return self.emis_paid_on_time * self.monthly_payment
    
    @property
    def remaining_amount(self):
        """Calculate remaining amount to be paid."""
        return self.repayments_left * self.monthly_payment
