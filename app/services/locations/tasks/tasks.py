from app.services.locations.commands.bulk_create_location_cluster_mappings import (
    BulkCreateClusterLocationMappings,
)
from app.services.locations.commands.bulk_validate_location_cluster_mappings import (
    BulkValidateClusterLocationMappings,
)
from app.services.locations.commands.create_location_cluster_mapping import (
    CreateLocationClusterMappings,
)

BulkValidateClusterLocationMappings.as_task()
BulkCreateClusterLocationMappings.as_task()
CreateLocationClusterMappings.as_task()

