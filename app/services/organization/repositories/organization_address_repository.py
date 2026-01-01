from sqlalchemy.exc import SQLAlchemyError

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_address import OrganizationAddress
from app.services.organization.schemas.create_organization_address import OrganizationAddressCreate
from app.services.organization.schemas.organization_address import OrganizationAddressRead
from sqlalchemy import Select, or_
from app.services.locations.models.tenant_location import TenantLocation
from sqlalchemy.orm import aliased


class OrganizationAddressRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=OrganizationAddress)

    async def create_address(self, dto: OrganizationAddressCreate) -> OrganizationAddressRead:
        try:
            address = OrganizationAddress(**dto.to_dict())
            address = await self.add_and_flush(address)
            return OrganizationAddressRead.model_validate(address.to_dict())
        except Exception as e:
            raise AppDatabaseError(message="Failed to create organization address", details={"error": str(e)})

    async def update_address(self, address: OrganizationAddress, update_data: dict) -> OrganizationAddressRead:
        try:
            for key, value in update_data.items():
                if hasattr(address, key):
                    setattr(address, key, value)
            await self.update_and_flush(address)
            return OrganizationAddressRead.model_validate(address)
        except Exception as e:
            raise AppDatabaseError(message="Failed to update organization address", details={"error": str(e)}) from e

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        if not search_query or not search_query.strip():
            return query

        search_term = f"%{search_query.strip()}%"
        
        city_alias = aliased(TenantLocation)
        state_alias = aliased(TenantLocation)
        country_alias = aliased(TenantLocation)
        postal_code_alias = aliased(TenantLocation)

        query = query.outerjoin(
            city_alias, OrganizationAddress.city_id == city_alias.id
        ).outerjoin(
            state_alias, OrganizationAddress.address_state_id == state_alias.id
        ).outerjoin(
            country_alias, OrganizationAddress.country_id == country_alias.id
        ).outerjoin(
            postal_code_alias, OrganizationAddress.postal_code_id == postal_code_alias.id
        )

        query = query.where(
            or_(
                OrganizationAddress.name.ilike(search_term),
                OrganizationAddress.tax_number.ilike(search_term),
                OrganizationAddress.address_line_1.ilike(search_term),
                OrganizationAddress.address_line_2.ilike(search_term),
                city_alias.name.ilike(search_term),
                city_alias.display_name.ilike(search_term),
                state_alias.name.ilike(search_term),
                state_alias.display_name.ilike(search_term),
                country_alias.name.ilike(search_term),
                country_alias.display_name.ilike(search_term),
                postal_code_alias.name.ilike(search_term),
                postal_code_alias.display_name.ilike(search_term),
            )
        )
        return query
