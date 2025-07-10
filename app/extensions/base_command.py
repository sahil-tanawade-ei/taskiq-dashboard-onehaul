class BaseCommand:
    async def validate_request(self):
        pass

    async def execute(self):
        await self.validate_request()
