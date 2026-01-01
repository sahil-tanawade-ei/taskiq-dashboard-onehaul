from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_

from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models import Margin
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.fetch_apply_margin import FetchApplyMarginRequest
from app.services.margins.schemas.margin import MarginRead
from app.services.margins.models.margin_attribute import MarginAttribute
from app.constants.enums.margin_enums import (
    MarginState,
    MarginAttributeState,
    MarginAttributeValueState,
    MarginSlabState,
)


class FetchApplyMargins(AsyncBaseCommand):
    def __init__(self, request_dto: FetchApplyMarginRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.margin_repo = MarginRepository(db_session)
        self.request_dto = request_dto


    async def execute(self):
        try:
            stmt = (
                select(Margin)
                .where(
                    and_(
                        Margin.margin_type == self.request_dto.margin_type,
                        Margin.state == MarginState.ACTIVE.value,
                    )
                )
                .options(
                    selectinload(Margin.margin_attributes)
                    .selectinload(MarginAttribute.margin_attribute_value),
                    selectinload(Margin.margin_attributes)
                    .selectinload(MarginAttribute.margin_slabs),
                )
            )

            result = await self.db_session.execute(stmt)
            margins = result.scalars().unique().all()

            # Convert to schema objects (MarginRead) including nested attributes
            margins_read = []
            for m in margins:
                m_dict = m.to_dict()
                # Ensure margin_attributes include nested structures
                # margin_attributes is a list of MarginAttribute models
                attrs = []
                for attr in getattr(m, "margin_attributes", []):
                    # Only include active margin_attributes
                    if getattr(attr, "state", None) != MarginAttributeState.ACTIVE.value:
                        continue

                    attr_dict = attr.to_dict()
                    # include attribute value (one-to-one) only if active
                    mav = getattr(attr, "margin_attribute_value", None)
                    if mav and getattr(mav, "state", None) == MarginAttributeValueState.ACTIVE.value:
                        attr_dict["margin_attribute_value"] = mav.to_dict()
                    else:
                        attr_dict["margin_attribute_value"] = None

                    # include slabs only with active state
                    slabs = [s.to_dict() for s in getattr(attr, "margin_slabs", []) if getattr(s, "state", None) == MarginSlabState.ACTIVE.value]
                    attr_dict["margin_slabs"] = slabs
                    attrs.append(attr_dict)

                m_dict["margin_attributes"] = attrs
                margins_read.append(MarginRead.model_validate(m_dict))

            return margins_read

        except Exception:
            raise
