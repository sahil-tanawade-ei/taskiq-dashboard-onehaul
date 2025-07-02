from sqlalchemy import func, Select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Dict, List, Any, Callable
from sqlalchemy.orm.attributes import InstrumentedAttribute


class BaseRepository:
    def __init__(self, db_session: AsyncSession, model: Any | None = None):
        self.db_session = db_session
        self.model = model

    def apply_direct_filter(
            self, query: Select, filters: Dict[str, Any], allowed_fields: List[str]
    ) -> Select:
        for key, value in filters.items():
            attr = getattr(self.model, key, None)
            if key in allowed_fields and isinstance(attr, InstrumentedAttribute):
                query = query.where(attr == value)
        return query

    def apply_indirect_filter(
            self, query: Select, filters: Dict[str, Any], allowed_fields: List[str]
    ) -> Select:
        for key, value in filters.items():
            if key in allowed_fields:
                method_name = f"apply_{key}_filter"
                method: Callable = getattr(self, method_name, None)
                if callable(method):
                    query = method(query, value)
        return query

    async def find_by_id(self, id_value: int):
        id_column = getattr(self.model, 'id', None)

        if not isinstance(id_column, InstrumentedAttribute):
            raise AttributeError(f"'id' is not a valid column on model {self.model.__tablename__}")

        query = select(self.model).where(id_column == id_value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def find_by(self, column_name: str, value):
        column_name = getattr(self.model, column_name, None)

        if not isinstance(column_name, InstrumentedAttribute):
            raise AttributeError(f"'{column_name}' is not a valid column on model {self.model.__tablename__}")

        query = select(self.model).where(column_name == value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def add_and_flush(self, instance):
        self.db_session.add(instance)
        await self.db_session.flush()
        return instance

    async def add_and_commit(self, instance):
        self.db_session.add(instance)
        await self.db_session.commit()
        return instance

    async def add_all_and_commit(self, instances):
        self.db_session.add_all(instances)
        await self.db_session.commit()
        return instances

    async def all(self, model, limit=None, offset=None):
        query = select(model)
        if limit is not None:
            query = query.limit(limit)
        if offset is not None:
            query = query.offset(offset)
        result = await self.db_session.execute(query)
        return result.scalars().all()

    async def delete(self, instance):
        await self.db_session.delete(instance)
        await self.db_session.commit()
        return True

    async def exists(self, model, column_name: str, value):
        query = select(model).where(getattr(model, column_name) == value)
        result = await self.db_session.execute(query)
        return result.first() is not None

    async def update(self, instance, **kwargs):
        for key, value in kwargs.items():
            setattr(instance, key, value)

        self.db_session.add(instance)

        return instance

    async def count(self, model):
        query = select(func.count()).select_from(model)
        result = await self.db_session.execute(query)
        return result.scalar_one()

    async def count_by(self, model, column_name: str, value):
        query = select(func.count()).select_from(model).where(getattr(model, column_name) == value)
        result = await self.db_session.execute(query)
        return result.scalar_one()

    async def first(self, model):
        query = select(model)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def last(self, model):
        query = select(model).order_by(model.id.desc())
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def find_by_filter(self, model, **filters):
        query = select(model)
        for key, value in filters.items():
            query = query.where(getattr(model, key) == value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def find_all_by_filter(self, model, **filters):
        query = select(model)
        for key, value in filters.items():
            query = query.where(getattr(model, key) == value)
        result = await self.db_session.execute(query)
        return result.scalars().all()

    async def find_first_by_filter(self, model, **filters):
        query = select(model)
        for key, value in filters.items():
            query = query.where(getattr(model, key) == value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def find_last_by_filter(self, model, **filters):
        query = select(model)
        for key, value in filters.items():
            query = query.where(getattr(model, key) == value)
        query = query.order_by(model.id.desc())
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def find_count_by_filter(self, model, **filters):
        query = select(func.count()).select_from(model)
        for key, value in filters.items():
            query = query.where(getattr(model, key) == value)
        result = await self.db_session.execute(query)
        return result.scalar_one()
