class BaseApiHandler:
    def validate_request(self):
        pass

    def execute(self):
        self.validate_request()
        raise NotImplementedError('Subclasses must implement the execute method.')
