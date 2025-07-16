from app.extensions.base_repository import BaseRepository
from app.services.locations.models.location import Location


class LocationRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=Location)
