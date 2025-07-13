from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.otp.models.otp import Otp
from app.services.otp.schemas.otp_schema import GetLatestOtp, OtpCreate
from app.core.error_handler import AppDatabaseError, AppBusinessLogicError


class OtpRepositories(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=Otp)

    async def create_otp(self, otp_data: OtpCreate) -> Otp:
        otp = Otp(**otp_data.model_dump())
        try:
            self.db_session.add(otp)
            await self.db_session.flush()
            return otp
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating OTP: {e!s}") from e
        except Exception as e:
            raise AppBusinessLogicError(f"Error occurred while creating OTP: {e!s}") from e

    async def mark_otp_used(self, otp: Otp) -> Otp | None:
        try:
            otp.is_used = True
            await self.add_and_flush(otp)
            return otp
        except SQLAlchemyError as e:
            await self.db_session.rollback()
            raise AppDatabaseError(f"Database error occurred while marking OTP as used: {e!s}") from e
        except Exception as e:
            await self.db_session.rollback()
            raise AppBusinessLogicError(f"Unexpected error occurred while marking OTP as used: {e!s}") from e

    # =============================== Repository Methods Read ===============================

    async def get_latest_otp(self, data: GetLatestOtp) -> Otp | None:
        current_time = datetime.now(timezone.utc)
        stmt = (
            select(Otp)
            .filter(
                Otp.contact_type == data.contact_type.value,
                Otp.contact_value == data.contact_value,
                Otp.purpose == data.purpose.value,
                Otp.platform == data.platform.value,
                Otp.is_used.is_(False),
                Otp.expires_at > current_time
            )
            .order_by(Otp.created_at.desc())
        )

        result = await self.db_session.execute(stmt)
        return result.scalars().first()
