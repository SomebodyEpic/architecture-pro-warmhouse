from typing import Optional
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.device import Device, DeviceState, DeviceStatus


class DeviceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(
        self,
        house_id: Optional[UUID] = None,
        device_type: Optional[str] = None,
        status: Optional[DeviceStatus] = None,
        page: int = 1,
        limit: int = 20
    ) -> tuple[list[Device], int]:
        query = select(Device).options(selectinload(Device.device_type))

        if house_id:
            query = query.where(Device.house_id == house_id)
        if status:
            query = query.where(Device.status == status)

        # Count total
        count_query = select(func.count()).select_from(Device)
        if house_id:
            count_query = count_query.where(Device.house_id == house_id)
        if status:
            count_query = count_query.where(Device.status == status)

        total_result = await self.session.execute(count_query)
        total = total_result.scalar() or 0

        # Get paginated results
        query = query.offset((page - 1) * limit).limit(limit)
        result = await self.session.execute(query)
        devices = list(result.scalars().all())

        return devices, total

    async def get_by_id(self, device_id: UUID) -> Optional[Device]:
        query = select(Device).options(
            selectinload(Device.device_type),
            selectinload(Device.state)
        ).where(Device.id == device_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_serial_number(self, serial_number: str) -> Optional[Device]:
        query = select(Device).where(Device.serial_number == serial_number)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def create(self, device: Device) -> Device:
        self.session.add(device)
        await self.session.commit()
        await self.session.refresh(device)

        # Create initial state
        state = DeviceState(device_id=device.id, is_on=False, properties={})
        self.session.add(state)
        await self.session.commit()

        return device

    async def update(self, device: Device) -> Device:
        await self.session.commit()
        await self.session.refresh(device)
        return device

    async def delete(self, device: Device) -> None:
        await self.session.delete(device)
        await self.session.commit()

    async def get_state(self, device_id: UUID) -> Optional[DeviceState]:
        query = select(DeviceState).where(DeviceState.device_id == device_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def update_state(self, state: DeviceState) -> DeviceState:
        await self.session.commit()
        await self.session.refresh(state)
        return state

