from sqlalchemy import Float, ForeignKey, String, Boolean, Integer, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantLocationClusters(PrimaryDbBaseModel):
    __tablename__ = "tenant_location_clusters"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=True)
    tenant_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    cluster_location_types: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)
    cluster_type: Mapped[str] = mapped_column(String, nullable=True)
    description: Mapped[str] = mapped_column(String, nullable=True)
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)
    added_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    tenant_id: Mapped[int | None] = mapped_column(ForeignKey("tenants.id"), nullable=True, index=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=True, index=True)
    state: Mapped[str] = mapped_column(String, nullable=False)
    
    # =========================== Relationships =========================

    tenant_location: Mapped["TenantLocation"] = relationship(foreign_keys=[tenant_location_id])
    added_by_user: Mapped["User"] = relationship(foreign_keys=[added_by_user_id])
    tenant: Mapped["Tenant"] = relationship(foreign_keys=[tenant_id])
    tenant_entity: Mapped["TenantEntity"] = relationship(foreign_keys=[tenant_entity_id])


    def __repr__(self) -> str:
        return (
            f"<TenantLocationClusters(id={self.id}, tenant_location_id={self.tenant_location_id}, name={self.name},"
            f"cluster_location_type={self.cluster_location_types}, cluster_type={self.cluster_type},"
            f"tenant_id={self.tenant_id}, tenant_entity_id={self.tenant_entity_id},"
            f"description={self.description}, tags={self.tags}, added_by_user_id={self.added_by_user_id}), state={self.state}>"
        )
