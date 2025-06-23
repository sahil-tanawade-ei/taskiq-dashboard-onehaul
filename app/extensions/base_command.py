class BaseCommand:
    def execute(self):
        raise NotImplementedError("Subclasses must implement the execute method.")
