from django.apps import AppConfig


class AuditConfig(AppConfig):
    name = 'apps.audit'

    def ready(self):
        from .signals import register_audit_signals

        register_audit_signals()