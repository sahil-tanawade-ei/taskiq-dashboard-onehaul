
from sqlalchemy import Boolean, Column, DateTime, func, text

from app.db.primary_db.base import BasePrimary
from app.db.utility_db.base import BaseUtility


class TimestampMixin:
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class SoftDeleteMixin:
    is_deleted = Column(Boolean, default=False, server_default=text("false"), nullable=False, index=True)
    deleted_at = Column(DateTime(timezone=True), nullable=True)


class PrimaryDbBaseModel(BasePrimary, TimestampMixin, SoftDeleteMixin):
    __abstract__ = True

    def to_dict(self, only: list[str] | None = None) -> dict:
        columns = self.__table__.columns.keys() if only is None else set(only)

        return {
            column: getattr(self, column, None)
            for column in columns
            if hasattr(self, column)
        }


class UtilityDbBaseModel(BaseUtility, TimestampMixin):
    __abstract__ = True

    def to_dict(self) -> dict:
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns.values()
        }
