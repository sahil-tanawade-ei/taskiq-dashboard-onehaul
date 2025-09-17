from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantEntityUser(PrimaryDbBaseModel):
    __tablename__ = 'tenant_entity_users'

    id = Column(Integer, primary_key=True)
    tenant_entity_id = Column(Integer, ForeignKey('tenant_entities.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    state = Column(String(50), default='active', nullable=False, index=True)

    # Relationships

    tenant_entity = relationship('TenantEntity', back_populates='tenant_entity_users')
    user = relationship('User')

    def __repr__(self):
        return (f"<TenantEntityUser(id={self.id}, tenant_entity_id={self.tenant_entity_id}, "
                f"user_id={self.user_id}, state='{self.state}')>")
