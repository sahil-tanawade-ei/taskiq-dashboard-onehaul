from collections.abc import Callable, Sequence
from enum import Enum
from typing import Any

from sqlalchemy import Row, RowMapping, Select, asc, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm.attributes import InstrumentedAttribute
from sqlalchemy.sql import Select

from app.core.error_handler import AppValidationError


class BaseRepository:
    def __init__(self, db_session: AsyncSession, model: Any | None = None):
        self.db_session = db_session
        self.model = model

    def _get_model(self):
        if self.model is None:
            raise AppValidationError("Model is not set for this repository.")
        return self.model

    def _get_tablename(self):
        model = self._get_model()
        tablename = getattr(model, '__tablename__', None)
        if not tablename:
            raise AppValidationError("Model does not have a __tablename__ attribute.")
        return tablename

    def _get_column(self, column_name: str):
        model = self._get_model()
        column = getattr(model, column_name, None)
        if not isinstance(column, InstrumentedAttribute):
            raise AppValidationError(f"'{column_name}' is not a valid column on model {self._get_tablename()}")
        return column

    # = This method is used to execute a query and return the results.
    async def execute_query(self, query: Select) -> Sequence[Row[Any] | RowMapping | Any]:
        result = await self.db_session.execute(query)
        return result.scalars().all()

    def apply_direct_filter(self, query: Select, filters: Any, allowed_fields: list[str]) -> Select:
        if not filters:
            return query

        filters_dict = filters.to_dict()

        for key in allowed_fields:
            if key in filters_dict and filters_dict[key] is not None:
                column = getattr(self.model, key, None)
                value = filters_dict[key]

                if isinstance(column, InstrumentedAttribute) and column is not None:
                    if isinstance(value, list) and all(isinstance(item, Enum) for item in value):
                        query = query.where(column.in_([item.value for item in value]))
                    elif isinstance(value, Enum):
                        query = query.where(column == value.value)
                    elif isinstance(value, list):
                        query = query.where(column.in_(value))
                    elif isinstance(value, str):
                        query = query.where(column.ilike(f"%{value}%"))
                    else:
                        query = query.where(column == value)

        return query

    # = This method is used to apply indirect filters on a query.
    def apply_indirect_filter(self, query: Select, filters, allowed_fields: list[str]) -> Select:
        if not filters:
            return query

        filters_dict = filters.to_dict()

        for key, value in filters_dict.items():
            if key not in allowed_fields:
                continue

            if key.endswith('_not_null'):
                method: Callable | None = getattr(self, 'apply_not_null_filter', None)
                if callable(method):
                    key = key[:-len('_not_null')]
                    query = method(query, key, value)
            else:
                method_name = f"apply_{key}_filter"
                method: Callable | None = getattr(self, method_name, None)
                if callable(method):
                    query = method(query, value)

        return query

    # = This method is used to apply a filter to exclude specific IDs from a query.
    def apply_except_ids_filter(self, query: Select, except_ids: list[int]) -> Select:
        if except_ids:
            return query.where(~self._get_model().id.in_(except_ids))
        return query

    def apply_not_null_filter(self, query: Select, column_name: str, value: bool) -> Select:
        column = self._get_column(column_name)

        if value:
            return query.where(column.is_not(None))
        else:
            return query.where(~column.is_not(None))

    # = This method is used to apply sorting on a query.
    def apply_sorting(self, query: Select, sort_by: str, sort_order: str) -> Select:
        sort_column = getattr(self.model, sort_by, None)

        if sort_column is not None:
            if sort_order.lower() == "desc":
                query = query.order_by(desc(sort_column))
            else:
                query = query.order_by(asc(sort_column))

        return query

    # = This method is used to find the total count of records based on a query.
    async def find_total_count_by_query(self, query: Select) -> int:
        model = self._get_model()
        count_query = query.with_only_columns(func.count(self._get_column('id'))).order_by(None)
        result = await self.db_session.execute(count_query)
        return result.scalar_one()

        # = This method is used to find a record by its ID.

    async def find_by_id(self, id_value: int):
        column = self._get_column('id')
        query = select(self._get_model()).where(column == id_value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    # = This method is used to find a record by a specific column and value.
    async def find_by(self, column_name: str, value):
        column = self._get_column(column_name)
        query = select(self._get_model()).where(column == value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def find_by_filter(self, **filters) -> Any:
        model = self._get_model()
        query = select(model)

        for key, value in filters.items():
            column = self._get_column(key)
            query = query.where(column == value)

        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    # = This method is used to add an instance to the session and flush it.
    async def add_and_flush(self, instance):
        self.db_session.add(instance)
        await self.db_session.flush()
        return instance

    # = This method is used to add an instance to the session and commit it.
    async def add_and_commit(self, instance):
        self.db_session.add(instance)
        await self.db_session.commit()
        return instance

    # = This method is used to add multiple instances to the session and commit them.
    async def add_all_and_commit(self, instances):
        self.db_session.add_all(instances)
        await self.db_session.commit()
        return instances

    # = This method is used to get all instances of a model with optional limit and offset.
    async def all(self, model, limit=None, offset=None):
        query = select(model)
        if limit is not None:
            query = query.limit(limit)
        if offset is not None:
            query = query.offset(offset)
        result = await self.db_session.execute(query)
        return result.scalars().all()

    # = This method is used to delete an instance from the session and commit the changes.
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

    async def find_or_initialized_by(self, filters):
        model = self._get_model()
        query = select(model)
        for key, value in filters.items():
            query = query.where(getattr(model, key) == value)
        result = await self.db_session.execute(query)
        instance = result.scalar_one_or_none()
        if instance:
            return instance
        return model(**filters)

    async def find_or_create_by(self, filters):
        model = self._get_model()
        query = select(model)
        for key, value in filters.items():
            query = query.where(getattr(model, key) == value)
        result = await self.db_session.execute(query)
        instance = result.scalar_one_or_none()
        if instance:
            return instance
        instance = model(**filters)
        self.db_session.add(instance)
        await self.db_session.commit()
        return instance
