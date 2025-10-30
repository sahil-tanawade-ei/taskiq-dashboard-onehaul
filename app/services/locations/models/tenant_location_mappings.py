from sqlalchemy import Float, ForeignKey, String, Boolean, Integer, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantLocationMapping(PrimaryDbBaseModel):
    __tablename__ = "tenant_location_mapping"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    object_id: Mapped[int] = mapped_column(ForeignKey("tenant_location_clusters.id"), nullable=False, index=True)
    object_type: Mapped[str] = mapped_column(String, nullable=False)

    parent_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    child_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)

    state: Mapped[str] = mapped_column(String, nullable=True)
    edit_state: Mapped[str] = mapped_column(String, nullable=True)
    # =========================== Relationships =========================

    object: Mapped["TenantLocationClusters"] = relationship(foreign_keys=[object_id])
    parent_location: Mapped["TenantLocation"] = relationship(foreign_keys=[parent_location_id])
    child_location: Mapped["TenantLocation"] = relationship(foreign_keys=[child_location_id])

    
    def __repr__(self) -> str:
        return (
            f"<TenantLocationMapping(id={self.id}, object_id={self.object_id}, object_type={self.object_type}, "
            f"parent_location_id={self.parent_location_id}, child_location_id={self.child_location_id}), state={self.state}, edit_state={self.edit_state}>"
        )