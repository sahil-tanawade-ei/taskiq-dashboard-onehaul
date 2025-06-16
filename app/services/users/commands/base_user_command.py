from sqlalchemy.ext.asyncio import AsyncSession


class BaseUserCommand:
    """
    Base class for user commands.
    This class should be inherited by all user command classes.
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    def execute(self):
        """
        Execute the command.
        This method should be implemented by subclasses.
        """
        raise NotImplementedError("Subclasses must implement this method.")
