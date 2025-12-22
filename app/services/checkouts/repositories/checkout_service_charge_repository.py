from app.extensions.base_repository import BaseRepository

from app.services.checkouts.models.checkout_service_charge import CheckoutServiceCharge


class CheckoutServiceChargeRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=CheckoutServiceCharge)
