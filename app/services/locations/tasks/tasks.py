from app.services.locations.commands.bulk_validate_location_cluster_mappings import (
    BulkValidateClusterLocationMappings,
)
from app.services.locations.commands.bulk_create_location_cluster_mappings import (
    BulkCreateClusterLocationMappings
)

BulkValidateClusterLocationMappings.as_task()
BulkCreateClusterLocationMappings.as_task()

