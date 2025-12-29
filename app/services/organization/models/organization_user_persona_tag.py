from sqlalchemy import Boolean, ForeignKey, String, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums.organization_enums import OrganizationPersonaType
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class OrganizationUserPersonaTag(PrimaryDbBaseModel):
    __tablename__ = "organization_user_persona_tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    persona_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False, index=True)
    tag: Mapped[str] = mapped_column(String, nullable=False)
    normalized_tag: Mapped[str] = mapped_column(String, nullable=False, index=True)  # For case-insensitive matching
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    tenant_entity: Mapped["TenantEntity"] = relationship("TenantEntity")

    __table_args__ = (
        UniqueConstraint(
            'persona_type', 'tenant_entity_id', 'normalized_tag',
            name='uq_organization_user_persona_tag_unique'
        ),
        Index('ix_organization_user_persona_tags_tenant_entity_persona', 'tenant_entity_id', 'persona_type'),
    )

    def __repr__(self) -> str:
        return (
            f"<OrganizationUserPersonaTag(id={self.id}, "
            f"persona_type={self.persona_type}, tenant_entity_id={self.tenant_entity_id}, tag={self.tag})>"
        )

