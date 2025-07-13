from app.core.error_handler import AppNotImplementedError


class BaseInternalApiHandler:
    def execute(self):
        raise AppNotImplementedError('Subclasses must implement the execute method.')
