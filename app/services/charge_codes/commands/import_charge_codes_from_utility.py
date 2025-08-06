from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.charge_codes.commands.list_charge_codes import ListChargeCodes
from utility_app.services.charge_codes.schemas.list_charge_codes import ListChargeCodesRequestDto

from app.constants.enums.global_enums import MaxPageLimit
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.commands.create_tenant_charge_code import CreateTenantChargeCode
from app.services.charge_codes.commands.create_tenant_charge_code_service import CreateTenantChargeCodeService
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.charge_codes.schemas.create_tenant_charge_code import (
    CreateTenantChargeCodeRequest,
)
from app.services.charge_codes.schemas.create_tenant_charge_code_service import CreateTenantChargeCodeServiceRequest
from app.services.charge_codes.schemas.import_charge_codes_from_utility import (
    ImportChargeCodesFromUtilityResponse,
)



class ImportChargeCodesFromUtility(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session)
        self.charge_code_repo = TenantChargeCodeRepository(db_session)

    async def execute(self) -> ImportChargeCodesFromUtilityResponse:
        existing_utility_ids = await self.charge_code_repo.get_existing_utility_charge_code_ids()

        utility_charge_codes = await self._get_utility_charge_codes(existing_utility_ids)

        return await self._import_utility_charge_codes(utility_charge_codes)

    @staticmethod
    async def _get_utility_charge_codes(utility_ids: list[int]) -> list[dict[str, Any]]:
        list_charge_code_dto = ListChargeCodesRequestDto.model_validate(
            {
                "filters": {"except_ids": utility_ids},
                "page_limit": MaxPageLimit.MAX
            }
        )
        utility_charge_codes = await ListChargeCodes(request_dto=list_charge_code_dto).run()

        utility_charge_codes = utility_charge_codes.to_dict()

        return utility_charge_codes["data"] or []

    async def _import_utility_charge_codes(
            self, charge_codes: list[dict[str, Any]]
    ) -> ImportChargeCodesFromUtilityResponse:

        for charge_code in charge_codes:
            charge_code["utility_charge_code_id"] = charge_code["id"]
            dto = CreateTenantChargeCodeRequest.model_validate(charge_code)
            tenant_charge_code = await CreateTenantChargeCode(request_dto=dto, db_session=self.db_session).run()
            services = charge_code['services']

            if services:
                await self._import_utility_charge_code_services(tenant_charge_code, services)

        return ImportChargeCodesFromUtilityResponse(
            success=True,
            message="Utility currencies imported successfully.",
            imported_charge_codes_count=len(charge_codes)
        )

    async def _import_utility_charge_code_services(self, tenant_charge_code, services):
        for service in services:
            # Create a clean copy and overwrite required fields
            cleaned_service = {
                "service_type": service.get("service_type"),
                "service_charge_type": service.get("service_charge_type"),
                "service_charge_tag": service.get("service_charge_tag"),
                "state": service.get("state", "active"),  # default to active if not given
                "is_default_service_charge": service.get("is_default_service_charge", False),
                "is_mandatory": service.get("is_mandatory", False),
                "utility_charge_code_service_id": service["id"],  # source service id
                "tenant_charge_code_id": tenant_charge_code.id,  # freshly created charge code ID
            }

            dto = CreateTenantChargeCodeServiceRequest.model_validate(cleaned_service)

            try:
                await CreateTenantChargeCodeService(
                    request_dto=dto,
                    db_session=self.db_session
                ).run()
            except Exception as e:
                # Optional: log the specific failure or continue
                print(f"Failed to import service {service.get('id')}: {e}")
                raise e  # or `continue` if you want to skip errors



