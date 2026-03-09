from django.apps import AppConfig


class DealersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dealers'
    verbose_name = 'Dealers'
    
    def ready(self):
        """Import signals when app is ready"""
        import dealers.signals  # noqa
