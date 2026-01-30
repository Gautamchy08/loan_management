"""
Management command to ingest data from Excel files.

Usage:
    python manage.py ingest_data
    python manage.py ingest_data --customers-only
    python manage.py ingest_data --loans-only
"""

from django.core.management.base import BaseCommand
import pandas as pd
from decimal import Decimal
from datetime import datetime
import os

from django.conf import settings
from loans.models import Customer, Loan


class Command(BaseCommand):
    help = 'Ingest data from Excel files into the database'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--customers-only',
            action='store_true',
            help='Only ingest customer data',
        )
        parser.add_argument(
            '--loans-only',
            action='store_true',
            help='Only ingest loan data',
        )
    
    def handle(self, *args, **options):
        customers_only = options.get('customers_only', False)
        loans_only = options.get('loans_only', False)
        
        if not loans_only:
            self.ingest_customers()
        
        if not customers_only:
            self.ingest_loans()
        
        # Reset sequences to avoid conflicts with auto-generated IDs
        self.reset_sequences()
        
        self.stdout.write(self.style.SUCCESS('Data ingestion completed!'))
    
    def reset_sequences(self):
        """Reset PostgreSQL sequences after data import."""
        from django.db import connection
        
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT setval('customers_customer_id_seq', 
                           COALESCE((SELECT MAX(customer_id) FROM customers), 1));
                """)
                cursor.execute("""
                    SELECT setval('loans_loan_id_seq', 
                           COALESCE((SELECT MAX(loan_id) FROM loans), 1));
                """)
            self.stdout.write(self.style.SUCCESS('Sequences reset successfully'))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'Could not reset sequences: {e}'))

    
    def ingest_customers(self):
        """Ingest customer data from Excel."""
        file_path = os.path.join(settings.BASE_DIR, 'customer_data.xlsx')
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return
        
        self.stdout.write('Ingesting customer data...')
        
        try:
            df = pd.read_excel(file_path)
            created_count = 0
            updated_count = 0
            
            for index, row in df.iterrows():
                try:
                    customer_id = int(row['Customer ID'])
                    
                    customer, created = Customer.objects.update_or_create(
                        customer_id=customer_id,
                        defaults={
                            'first_name': str(row['First Name']),
                            'last_name': str(row['Last Name']),
                            'age': int(row['Age']) if pd.notna(row.get('Age')) else None,
                            'phone_number': str(int(row['Phone Number'])),
                            'monthly_salary': Decimal(str(row['Monthly Salary'])),
                            'approved_limit': Decimal(str(row['Approved Limit'])),
                        }
                    )
                    
                    if created:
                        created_count += 1
                    else:
                        updated_count += 1
                        
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'Row {index}: {str(e)}'))
            
            self.stdout.write(self.style.SUCCESS(
                f'Customers: {created_count} created, {updated_count} updated'
            ))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {str(e)}'))
    
    def ingest_loans(self):
        """Ingest loan data from Excel."""
        file_path = os.path.join(settings.BASE_DIR, 'loan_data.xlsx')
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return
        
        self.stdout.write('Ingesting loan data...')
        
        try:
            df = pd.read_excel(file_path)
            created_count = 0
            updated_count = 0
            errors = 0
            
            for index, row in df.iterrows():
                try:
                    customer_id = int(row['Customer ID'])
                    loan_id = int(row['Loan ID'])
                    
                    # Get customer
                    try:
                        customer = Customer.objects.get(customer_id=customer_id)
                    except Customer.DoesNotExist:
                        errors += 1
                        continue
                    
                    # Parse dates
                    start_date = row['Date of Approval']
                    end_date = row['End Date']
                    
                    if isinstance(start_date, str):
                        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
                    elif hasattr(start_date, 'date'):
                        start_date = start_date.date()
                    
                    if isinstance(end_date, str):
                        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
                    elif hasattr(end_date, 'date'):
                        end_date = end_date.date()
                    
                    loan, created = Loan.objects.update_or_create(
                        loan_id=loan_id,
                        defaults={
                            'customer': customer,
                            'loan_amount': Decimal(str(row['Loan Amount'])),
                            'tenure': int(row['Tenure']),
                            'interest_rate': Decimal(str(row['Interest Rate'])),
                            'monthly_payment': Decimal(str(row['Monthly payment'])),
                            'emis_paid_on_time': int(row['EMIs paid on Time']),
                            'start_date': start_date,
                            'end_date': end_date,
                        }
                    )
                    
                    if created:
                        created_count += 1
                    else:
                        updated_count += 1
                        
                except Exception as e:
                    errors += 1
            
            self.stdout.write(self.style.SUCCESS(
                f'Loans: {created_count} created, {updated_count} updated, {errors} errors'
            ))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {str(e)}'))
