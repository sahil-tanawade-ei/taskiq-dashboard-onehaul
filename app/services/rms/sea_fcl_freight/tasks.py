from app.services.rms.sea_fcl_freight.commands.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.commands.import_sea_fcl_freight_rates import (
    ImportSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.commands.review_bulk_sea_fcl_freight_rates import (
    ReviewBulkSeaFclFreightRates,
)

BulkValidateSeaFclFreightRates.as_task()

ReviewBulkSeaFclFreightRates.as_task()

ImportSeaFclFreightRates.as_task()
