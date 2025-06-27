from sqlalchemy import Boolean, Column, DateTime, Integer, func, text

from app.core.model_base import Base


class TimestampMixin:
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class SoftDeleteMixin:
    is_deleted = Column(Boolean, default=False, server_default=text("false"), nullable=False, index=True)
    deleted_at = Column(DateTime(timezone=True), nullable=True)


class BaseModelMixin(Base, TimestampMixin, SoftDeleteMixin):
    __abstract__ = True

    def to_dict(self) -> dict:
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns.values()
        }
