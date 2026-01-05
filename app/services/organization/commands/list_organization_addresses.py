from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.organization_enums import (
    OrganizationDocumentCategory,
    OrganizationDocumentSourceType,
    OrganizationPersonaState,
)
from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_address import OrganizationAddress
from app.services.organization.models.organization_address_poc import OrganizationAddressPoc
from app.services.organization.models.organization_document import OrganizationDocument
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.repositories.organization_address_repository import (
    OrganizationAddressRepository,
)
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.list_organization_addresses import (
    ListOrganizationAddressesRequestDto,
    ListOrganizationAddressesResponseDto,
    OrganizationAddressReadFull,
    OrganizationPocReadSummary,
    SezProofReadSummary,
    DirectFilterFields,
    IndirectFilterFields,
)


class ListOrganizationAddresses(AsyncBaseCommand):
    def __init__(self, request_dto: ListOrganizationAddressesRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)
        self.organization_address_repo = OrganizationAddressRepository(db_session=db_session)
        self.tenant_entity_id = tenant_entity_id
    async def execute(self) -> ListOrganizationAddressesResponseDto:
        organization_persona_id = self.request_dto.organization_persona_id

        persona_query = select(OrganizationPersona).where(
            OrganizationPersona.id == organization_persona_id,
            OrganizationPersona.tenant_entity_id == self.tenant_entity_id
        )
        persona_result = await self.db_session.execute(persona_query)
        persona = persona_result.scalar_one_or_none()

        if not persona:
            raise AppNotFoundError(f"Organization persona with id {organization_persona_id} not found")
        
        query = select(OrganizationAddress).where(
            OrganizationAddress.organization_persona_id == organization_persona_id
        ).options(
            selectinload(OrganizationAddress.city),
            selectinload(OrganizationAddress.address_state),
            selectinload(OrganizationAddress.country),
            selectinload(OrganizationAddress.postal_code),
        )

        query = self.organization_address_repo.apply_direct_filter(
            query, self.request_dto.filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.organization_address_repo.apply_indirect_filter(
            query, self.request_dto.filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.organization_address_repo.find_total_count_by_query(query)

        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        query = query.offset((page - 1) * page_limit).limit(page_limit)

        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order
        query = self.organization_address_repo.apply_sorting(query, sort_by, sort_order)

        result = await self.db_session.execute(query)
        addresses = result.scalars().all()

        address_ids = [addr.id for addr in addresses if addr.is_sez]
        sez_proof_docs_map = {}
        if address_ids:
            sez_proof_query = select(OrganizationDocument).where(
                OrganizationDocument.organization_persona_id == organization_persona_id,
                OrganizationDocument.source_type == OrganizationDocumentSourceType.ORGANIZATION_ADDRESS.value,
                OrganizationDocument.document_category == OrganizationDocumentCategory.SEZ_PROOF.value,
                OrganizationDocument.source_id.in_(address_ids)
            )
            sez_proof_result = await self.db_session.execute(sez_proof_query)
            sez_proof_docs = sez_proof_result.scalars().all()
            sez_proof_docs_map = {doc.source_id: doc for doc in sez_proof_docs}

        address_data = []
        for addr in addresses:
            addr_dict = {
                "id": addr.id,
                "organization_persona_id": addr.organization_persona_id,
                "name": addr.name,
                "address_types": addr.address_types,
                "is_sez": addr.is_sez,
                "tax_number": addr.tax_number,
                "address_line_1": addr.address_line_1,
                "address_line_2": addr.address_line_2,
                "city_id": addr.city_id,
                "address_state_id": addr.address_state_id,
                "country_id": addr.country_id,
                "postal_code_id": addr.postal_code_id,
                "state": addr.state,
                "created_at": addr.created_at,
                "updated_at": addr.updated_at,
            }

            if addr.city:
                addr_dict["city"] = {
                    "id": addr.city.id,
                    "name": addr.city.name,
                    "country_code": addr.city.country_code if hasattr(addr.city, "country_code") else None,
                }

            if addr.address_state:
                addr_dict["address_state"] = {
                    "id": addr.address_state.id,
                    "name": addr.address_state.name,
                    "country_code": addr.address_state.country_code if hasattr(addr.address_state, "country_code") else None,
                }

            if addr.country:
                addr_dict["country"] = {
                    "id": addr.country.id,
                    "name": addr.country.name,
                    "country_code": addr.country.country_code if hasattr(addr.country, "country_code") else None,
                }

            if addr.postal_code:
                addr_dict["postal_code"] = {
                    "id": addr.postal_code.id,
                    "name": addr.postal_code.name,
                    "country_code": addr.postal_code.country_code if hasattr(addr.postal_code, "country_code") else None,
                }

            pocs = []
            addr_poc_query = select(OrganizationAddressPoc).where(
                OrganizationAddressPoc.organization_address_id == addr.id
            ).options(
                selectinload(OrganizationAddressPoc.poc)
            )
            addr_poc_result = await self.db_session.execute(addr_poc_query)
            addr_pocs = addr_poc_result.scalars().all()
            
            for addr_poc in addr_pocs:
                poc = addr_poc.poc
                if poc:
                    poc_dict = {
                        "id": poc.id,
                        "organization_persona_id": poc.organization_persona_id,
                        "organization_user_id": poc.organization_user_id,
                        "name": poc.name,
                        "primary_email": poc.primary_email,
                        "alternate_email": poc.alternate_email,
                        "primary_mobile_number": poc.primary_mobile_number,
                        "primary_mobile_country_code": poc.primary_mobile_country_code,
                        "alternate_mobile_number": poc.alternate_mobile_number,
                        "alternate_mobile_country_code": poc.alternate_mobile_country_code,
                        "work_scope": poc.work_scope,
                        "state": poc.state,
                        "created_at": poc.created_at,
                        "updated_at": poc.updated_at,
                    }
                    pocs.append(OrganizationPocReadSummary.model_validate(poc_dict))

            addr_dict["pocs"] = pocs

            if addr.is_sez:
                sez_proof_doc = sez_proof_docs_map.get(addr.id)
                if sez_proof_doc:
                    addr_dict["sez_proof"] = {
                        "id": sez_proof_doc.id,
                        "document_name": sez_proof_doc.document_name,
                        "document_type": sez_proof_doc.document_type,
                        "document_category": sez_proof_doc.document_category,
                        "document_url": sez_proof_doc.document_url,
                    }
                else:
                    addr_dict["sez_proof"] = None
            else:
                addr_dict["sez_proof"] = None

            address_data.append(OrganizationAddressReadFull.model_validate(addr_dict))

        return ListOrganizationAddressesResponseDto(
            data=address_data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

