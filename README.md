# Credit Approval System

A production-ready Django REST API for loan eligibility checking and credit approval.

**Developed by:** Gautam Kumar Choudhary

## Tech Stack

- **Django 6.0** + Django REST Framework
- **PostgreSQL** - Database
- **Celery + Redis** - Background task processing
- **Docker & Docker Compose** - Containerization

## Quick Start

### Using Docker (Recommended)

```bash
# Build and start all services
docker compose up --build

# In a separate terminal, ingest the Excel data
docker compose exec web python manage.py ingest_data
```

The API will be available at: `http://localhost:8000/api/`

## API Endpoints with Demo Data

### 1. Register Customer

**POST** `/api/register`

**Request:**
```json
{
  "first_name": "Rahul",
  "last_name": "Sharma",
  "age": 28,
  "monthly_income": 75000,
  "phone_number": "9876543210"
}
```

**Response:**
```json
{
  "customer_id": 301,
  "name": "Rahul Sharma",
  "age": 28,
  "monthly_income": 75000.0,
  "approved_limit": 2700000,
  "phone_number": "9876543210"
}
```

---

### 2. Check Eligibility

**POST** `/api/check-eligibility`

**Request:**
```json
{
  "customer_id": 1,
  "loan_amount": 500000,
  "interest_rate": 12,
  "tenure": 24
}
```

**Response (Approved):**
```json
{
  "customer_id": 1,
  "approval": true,
  "interest_rate": 12,
  "corrected_interest_rate": 12,
  "tenure": 24,
  "monthly_installment": 23536.74
}
```

**Response (Rejected):**
```json
{
  "customer_id": 1,
  "approval": false,
  "interest_rate": 8,
  "corrected_interest_rate": 12,
  "tenure": 24,
  "monthly_installment": 23536.74
}
```

---

### 3. Create Loan

**POST** `/api/create-loan`

**Request:**
```json
{
  "customer_id": 1,
  "loan_amount": 500000,
  "interest_rate": 12,
  "tenure": 24
}
```

**Response (Success):**
```json
{
  "loan_id": 783,
  "customer_id": 1,
  "loan_approved": true,
  "message": "Loan approved successfully",
  "monthly_installment": 23536.74
}
```

**Response (Rejected):**
```json
{
  "loan_id": null,
  "customer_id": 1,
  "loan_approved": false,
  "message": "Credit score too low",
  "monthly_installment": null
}
```

---

### 4. View Loan

**GET** `/api/view-loan/1`

**Response:**
```json
{
  "loan_id": 1,
  "customer": {
    "id": 14,
    "first_name": "Avinash",
    "last_name": "Sharma",
    "phone_number": "9998887776",
    "age": 35
  },
  "loan_amount": 450000.0,
  "interest_rate": 14.5,
  "monthly_installment": 18750.0,
  "tenure": 30
}
```

---

### 5. View All Customer Loans

**GET** `/api/view-loans/1`

**Response:**
```json
[
  {
    "loan_id": 7798,
    "loan_amount": 300000.0,
    "interest_rate": 11.5,
    "monthly_installment": 13478.0,
    "repayments_left": 18
  },
  {
    "loan_id": 7799,
    "loan_amount": 500000.0,
    "interest_rate": 12.0,
    "monthly_installment": 23536.74,
    "repayments_left": 24
  }
]
```

---

## Credit Score Rules

| Credit Score | Decision |
|--------------|----------|
| > 50 | Approve |
| 30-50 | Approve only if interest > 12% |
| 10-30 | Approve only if interest > 16% |
| < 10 | Reject |
| EMIs > 50% salary | Reject |

---

## Project Structure

```
loan_management/
├── credit_approval/          # Django project config
├── loans/                    # Main application
│   ├── models/               # Customer, Loan models
│   ├── services/             # Business logic
│   ├── controllers/          # API endpoints
│   ├── serializers/          # Request/Response validation
│   ├── routes/               # URL routing
│   ├── tasks/                # Background tasks (Celery)
│   └── utils/                # EMI calculation
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```
