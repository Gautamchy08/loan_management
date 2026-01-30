"""
Background Tasks for data ingestion.

Uses Celery to process Excel files and populate the database
with customer and loan data.
"""

from celery import shared_task
import pandas as pd
from decimal import Decimal
from datetime import datetime
import os

from django.conf import settings


@shared_task(name='loans.tasks.ingest_customer_data')
def ingest_customer_data(file_path=None):
    """
    Ingest customer data from Excel file.
    
    Args:
        file_path: Path to the Excel file. Defaults to 'customer_data.xlsx'
    
    Returns:
        Dictionary with ingestion results
    """
    from loans.models import Customer
    
    if not file_path:
        file_path = os.path.join(settings.BASE_DIR, 'customer_data.xlsx')
    
    try:
        df = pd.read_excel(file_path)
        
        created_count = 0
        updated_count = 0
        errors = []
        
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
                errors.append(f"Row {index}: {str(e)}")
        
        return {
            'status': 'success',
            'created': created_count,
            'updated': updated_count,
            'errors': errors
        }
    
    except FileNotFoundError:
        return {
            'status': 'error',
            'message': f'File not found: {file_path}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'message': str(e)
        }


@shared_task(name='loans.tasks.ingest_loan_data')
def ingest_loan_data(file_path=None):
    """
    Ingest loan data from Excel file.
    
    Args:
        file_path: Path to the Excel file. Defaults to 'loan_data.xlsx'
    
    Returns:
        Dictionary with ingestion results
    """
    from loans.models import Customer, Loan
    
    if not file_path:
        file_path = os.path.join(settings.BASE_DIR, 'loan_data.xlsx')
    
    try:
        df = pd.read_excel(file_path)
        
        created_count = 0
        updated_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                customer_id = int(row['Customer ID'])
                loan_id = int(row['Loan ID'])
                
                # Get customer
                try:
                    customer = Customer.objects.get(customer_id=customer_id)
                except Customer.DoesNotExist:
                    errors.append(f"Row {index}: Customer {customer_id} not found")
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
                errors.append(f"Row {index}: {str(e)}")
        
        return {
            'status': 'success',
            'created': created_count,
            'updated': updated_count,
            'errors': errors[:10]  # Limit errors in response
        }
    
    except FileNotFoundError:
        return {
            'status': 'error',
            'message': f'File not found: {file_path}'
        }
    except Exception as e:
        return {
            'status': 'error',
            'message': str(e)
        }


@shared_task(name='loans.tasks.ingest_all_data')
def ingest_all_data():
    """
    Ingest all data from Excel files.
    First ingests customers, then loans.
    
    Returns:
        Dictionary with combined results
    """
    customer_result = ingest_customer_data()
    loan_result = ingest_loan_data()
    
    return {
        'customers': customer_result,
        'loans': loan_result
    }
