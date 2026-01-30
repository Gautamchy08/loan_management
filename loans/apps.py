from django.apps import AppConfig


class LoansConfig(AppConfig):
    """Configuration for the loans application."""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'loans'
    verbose_name = 'Loan Management'
    
    def ready(self):
        """Import signals and tasks when app is ready."""
        # Import tasks to register with Celery
        try:
            from loans import tasks  # noqa
        except ImportError:
            pass
