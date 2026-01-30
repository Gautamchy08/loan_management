"""
Script to reset PostgreSQL sequences after data import.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'credit_approval.settings')
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    # Reset customer_id sequence
    cursor.execute("""
        SELECT setval('customers_customer_id_seq', 
               COALESCE((SELECT MAX(customer_id) FROM customers), 1));
    """)
    print("Customer sequence reset")
    
    # Reset loan_id sequence  
    cursor.execute("""
        SELECT setval('loans_loan_id_seq', 
               COALESCE((SELECT MAX(loan_id) FROM loans), 1));
    """)
    print("Loan sequence reset")

print("All sequences reset successfully!")
