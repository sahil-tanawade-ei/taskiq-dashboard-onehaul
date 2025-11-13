from collections.abc import Callable, Sequence
from enum import Enum
from typing import Any
from sqlalchemy import Row, RowMapping, Select, asc, desc, func, ARRAY, exists
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import Load, joinedload, selectinload
from sqlalchemy.orm.attributes import InstrumentedAttribute
from sqlalchemy.sql import Select

from app.core.error_handler import AppValidationError


class BaseRepository:
    def __init__(self, db_session: AsyncSession, model: Any | None = None):
        self.db_session = db_session
        self.model = model
        self.hook = None

    # ================================ Readers ========================================
    # Readers are used to query data without mutating it.
    # Includes query execution, filtering, sorting, and record lookups.
    # =================================================================================

    async def execute_query(self, query: Select) -> Sequence[Row[Any] | RowMapping | Any]:
        result = await self.db_session.execute(query)
        return result.scalars().all()

    async def exists(self, column_name: str, value: Any) -> bool:
        column = self._get_column(column_name)
        model = self._get_model()

        query = select(exists().where(column == value))
        result = await self.db_session.execute(query)
        return result.scalar()


    def apply_direct_filter(self, query: Select, filters: Any, allowed_fields: list[str]) -> Select:
        if not filters:
            return query

        filters_dict = filters.to_dict()

        for key in allowed_fields:
            if key in filters_dict and filters_dict[key] is not None:
                column = getattr(self.model, key, None)
                value = filters_dict[key]

                if isinstance(column, InstrumentedAttribute) and column is not None:
                    try:
                        col_type = getattr(column.property, "columns", [None])[0].type
                    except Exception:
                        col_type = None
                    is_array_col = isinstance(col_type, ARRAY)
                    if isinstance(value, list) and all(isinstance(item, Enum) for item in value):
                        query = query.where(column.in_([item.value for item in value]))
                    elif isinstance(value, Enum):
                        query = query.where(column == value.value)
                    elif is_array_col:
                        if isinstance(value, list):
                            query = query.where(column.op('&&')(value))
                        else:
                            query = query.where(column.any(value))
                    elif isinstance(value, list):
                        query = query.where(column.in_(value))
                    else:
                        query = query.where(column == value)
                        
        return query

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

    def apply_sorting(self, query: Select, sort_by: str, sort_order: str) -> Select:
        sort_column = getattr(self.model, sort_by, None)

        if sort_column is not None:
            if sort_order.lower() == "desc":
                query = query.order_by(desc(sort_column))
            else:
                query = query.order_by(asc(sort_column))

        return query

    async def find_total_count_by_query(self, query: Select) -> int:
        count_query = query.with_only_columns(func.count(self._get_column('id'))).order_by(None)
        result = await self.db_session.execute(count_query)
        return result.scalar_one()

    async def find_by_id(self, id_value: int):
        column = self._get_column('id')
        query = select(self._get_model()).where(column == id_value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def find_by(self, column_name: str, value):
        column = self._get_column(column_name)
        query = select(self._get_model()).where(column == value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def find_multiples(self, filters: dict[str, Any]):
        model = self._get_model()
        query = select(model)
        for key, value in filters.items():
            query = query.where(getattr(model, key) == value)
        result = await self.db_session.execute(query)
        return result.scalars().all()


    async def where_in(self, column_name: str, values: list[Any]):
        if not values:
            return []

        column = self._get_column(column_name)
        query = select(self._get_model()).where(column.in_(values))
        result = await self.db_session.execute(query)
        return result.scalars().all()

    # ================================ Writers ========================================
    # Writers are used to mutate database state (insert, update, flush).
    # Lifecycle hooks (before_create, before_update, after_create, after_update)
    # are triggered if a hook object is available.
    # =================================================================================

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

    async def add_and_flush(self, instance):
        if self.hook:
            await self.hook.run_hooks("before_create", instance)
            await self.hook.run_hooks("before_flush", instance)

        self.db_session.add(instance)
        await self.db_session.flush()

        if self.hook:
            await self.hook.run_hooks("after_create", instance)
            await self.hook.run_hooks("after_flush", instance)
        return instance

    async def update_and_flush(self, instance):
        if self.hook:
            await self.hook.run_hooks("before_update", instance)
            await self.hook.run_hooks("before_flush", instance)

        self.db_session.add(instance)
        await self.db_session.flush()

        if self.hook:
            await self.hook.run_hooks("after_update", instance)
            await self.hook.run_hooks("after_flush", instance)
        return instance

    async def update(self, instance, **kwargs):
        for key, value in kwargs.items():
            setattr(instance, key, value)

        if self.hook:
            await self.hook.run_hooks("before_update", instance)

        self.db_session.add(instance)
        return instance

    async def get_associations_by_joinedload(
            self,
            model: Any,
            filters: dict[str, Any],
            includes: list[str] | None = None
    ):
        """
        Fetch a single object by filters with dynamic joinedload includes.
        Supports nested relations like ["tenant", "tenant.tenant_preferences"].
        """
        options = []
        includes = includes or []

        for path in includes:
            parts = path.split(".")
            current_loader: Load = joinedload(getattr(model, parts[0]))
            current_model = getattr(model, parts[0]).property.mapper.class_

            for part in parts[1:]:
                current_loader = current_loader.joinedload(getattr(current_model, part))
                current_model = getattr(current_model, part).property.mapper.class_

            options.append(current_loader)

        conditions = [
            getattr(model, col) == val
            for col, val in filters.items()
        ]

        query = (
            select(model)
            .where(*conditions)
            .options(*options)
        )

        result = await self.db_session.execute(query)
        return result.scalars().first()

    async def get_associations_by_selectin(
        self,
            model: Any,
            filters: dict[str, Any],
            includes: list[str] | None = None
    ) -> Row[Any] | RowMapping | None | Any:
        options = []
        includes = includes or []

        for path in includes:
            parts = path.split(".")
            current_loader: Load = selectinload(getattr(model, parts[0]))
            current_model = getattr(model, parts[0]).property.mapper.class_

            for part in parts[1:]:
                current_loader = current_loader.selectinload(getattr(current_model, part))
                current_model = getattr(current_model, part).property.mapper.class_

            options.append(current_loader)

        conditions = [
            getattr(model, col) == val
            for col, val in filters.items()
        ]

        query = (
            select(model)
            .where(*conditions)
            .options(*options)
        )

        result = await self.db_session.execute(query)
        return result.scalars().first()

    async def update_columns(self, instance, **kwargs):
        for key, value in kwargs.items():
            setattr(instance, key, value)

        self.db_session.add(instance)
        await self.db_session.flush()

        return instance

    # ========================= Private Methods ================================
    # Internal utilities for model, table, and column resolution.
    # These should not be called directly outside the repository.
    # ===========================================================================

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
