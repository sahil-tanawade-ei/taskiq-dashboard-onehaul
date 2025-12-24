from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, validates, relationship
from utility_app.constants.enums.global_enums import ServiceTerm, ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SearchSeaFclFreightRoute(PrimaryDbBaseModel):
    __tablename__ = 'search_sea_fcl_freight_routes'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rate_card_id: Mapped[int] = mapped_column(ForeignKey('search_sea_fcl_freight_rate_cards.id'), nullable=False,
                                              index=True)
    origin_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)
    destination_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True)
    service_id: Mapped[int | None] = mapped_column(nullable=True)
    service_type: Mapped[str] = mapped_column(nullable=False)
    sequence: Mapped[int] = mapped_column(nullable=False)
    is_point_service: Mapped[bool] = mapped_column(nullable=False, default=False)
    state: Mapped[str] = mapped_column(nullable=False)


    #relationships

    rate_card: Mapped['SearchSeaFclFreightRateCard'] = relationship(
        'SearchSeaFclFreightRateCard',
        foreign_keys=[rate_card_id],
        back_populates='routes',
    )


    @validates('service_type')

    def validate_service_type(self, key: str, value: str) -> str:
        if value is None:
            raise AppValidationError('invalid value for service_type')
        val = value.lower()
        allowed = ServiceType.__members__.values()
        if val not in allowed:
            raise AppValidationError(f"Invalid service_term: {value}. Allowed: {', '.join(sorted(allowed))}")
        return val
