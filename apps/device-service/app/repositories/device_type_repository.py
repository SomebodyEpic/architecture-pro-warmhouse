from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.device import DeviceType


class DeviceTypeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> list[DeviceType]:
        query = select(DeviceType)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_id(self, type_id: UUID) -> Optional[DeviceType]:
        query = select(DeviceType).where(DeviceType.id == type_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Optional[DeviceType]:
        query = select(DeviceType).where(DeviceType.code == code)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def create(self, device_type: DeviceType) -> DeviceType:
        self.session.add(device_type)
        await self.session.commit()
        await self.session.refresh(device_type)
        return device_type

