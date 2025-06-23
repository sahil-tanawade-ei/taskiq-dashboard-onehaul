from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select


class BaseRepository:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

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

    async def find_by_id(self, model, id_value):
        query = select(model).where(model.id == id_value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def find_by(self, model, column_name: str, value):
        query = select(model).where(getattr(model, column_name) == value)
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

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
        await self.db_session.commit()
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

    async def find_all_with_pagination(self, model, page: int, page_size: int):
        query = select(model)
        count_query = select(func.count()).select_from(model)

        result_count = await self.db_session.execute(count_query)
        total_count = result_count.scalar_one()

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db_session.execute(query)
        items = result.scalars().all()

        return {
            "items": items,
            "total_count": total_count,
            "page": page,
            "page_size": page_size
        }

    async def find_all_by_filter_with_pagination(self, model, page: int, page_size: int, **filters):
        query = select(model)
        count_query = select(func.count()).select_from(model)

        for key, value in filters.items():
            query = query.where(getattr(model, key) == value)
            count_query = count_query.where(getattr(model, key) == value)

        result_count = await self.db_session.execute(count_query)
        total_count = result_count.scalar_one()

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db_session.execute(query)
        items = result.scalars().all()

        return {
            "items": items,
            "total_count": total_count,
            "page": page,
            "page_size": page_size
        }
