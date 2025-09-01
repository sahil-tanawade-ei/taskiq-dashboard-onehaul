from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.communications.models.communication_fcm_device import CommunicationFcmDevice
from app.services.communications.schemas.communication_fcm_device import (
    CommunicationFcmDeviceCreate,
    CommunicationFcmDeviceRead,
)


class CommunicationFcmDeviceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=CommunicationFcmDevice)

    async def create_fcm_device(self, dto: CommunicationFcmDeviceCreate) -> CommunicationFcmDeviceRead:
        try:
            fcm_device = dto.to_dict()
            fcm_device = await self.find_or_initialized_by(fcm_device)
            await self.add_and_flush(fcm_device)
            return CommunicationFcmDeviceRead.model_validate(fcm_device)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create fcm device", details={"error": str(e)}) from e
