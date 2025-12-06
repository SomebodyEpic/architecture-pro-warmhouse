import uuid
from datetime import datetime
from typing import Optional
from uuid import UUID

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.device import Device, DeviceStatus
from app.models.schemas import DeviceCreate, DeviceUpdate, DeviceCommandRequest, CommandResponse
from app.repositories.device_repository import DeviceRepository
from app.repositories.device_type_repository import DeviceTypeRepository


class DeviceService:
    def __init__(self, session: AsyncSession):
        self.device_repo = DeviceRepository(session)
        self.device_type_repo = DeviceTypeRepository(session)

    async def get_devices(
        self,
        house_id: Optional[UUID] = None,
        device_type: Optional[str] = None,
        status: Optional[DeviceStatus] = None,
        page: int = 1,
        limit: int = 20
    ) -> tuple[list[Device], int]:
        return await self.device_repo.get_all(
            house_id=house_id,
            device_type=device_type,
            status=status,
            page=page,
            limit=limit
        )

    async def get_device(self, device_id: UUID) -> Optional[Device]:
        return await self.device_repo.get_by_id(device_id)

    async def create_device(self, data: DeviceCreate) -> Device:
        # Check if device type exists
        device_type = await self.device_type_repo.get_by_id(data.type_id)
        if not device_type:
            raise ValueError(f"Device type with id {data.type_id} not found")

        # Check if serial number is unique
        existing = await self.device_repo.get_by_serial_number(data.serial_number)
        if existing:
            raise ValueError(f"Device with serial number {data.serial_number} already exists")

        device = Device(
            name=data.name,
            type_id=data.type_id,
            house_id=data.house_id,
            room_id=data.room_id,
            serial_number=data.serial_number,
            manufacturer=data.manufacturer,
            model=data.model,
            status=DeviceStatus.INACTIVE,
            is_online=False
        )

        return await self.device_repo.create(device)

    async def update_device(self, device_id: UUID, data: DeviceUpdate) -> Optional[Device]:
        device = await self.device_repo.get_by_id(device_id)
        if not device:
            return None

        if data.name is not None:
            device.name = data.name
        if data.room_id is not None:
            device.room_id = data.room_id
        if data.status is not None:
            device.status = data.status

        return await self.device_repo.update(device)

    async def delete_device(self, device_id: UUID) -> bool:
        device = await self.device_repo.get_by_id(device_id)
        if not device:
            return False

        await self.device_repo.delete(device)
        return True

    async def get_device_state(self, device_id: UUID):
        return await self.device_repo.get_state(device_id)

    async def send_command(
        self,
        device_id: UUID,
        command: DeviceCommandRequest
    ) -> CommandResponse:
        device = await self.device_repo.get_by_id(device_id)
        if not device:
            raise ValueError(f"Device with id {device_id} not found")

        command_id = str(uuid.uuid4())
        now = datetime.utcnow()

        # Handle command locally (simplified logic)
        state = await self.device_repo.get_state(device_id)
        if state:
            if command.command_type == "turn_on":
                state.is_on = True
            elif command.command_type == "turn_off":
                state.is_on = False
            elif command.command_type == "set_value" and command.parameters:
                state.properties.update(command.parameters)

            await self.device_repo.update_state(state)

        # Notify monolith about state change (optional integration)
        try:
            async with httpx.AsyncClient() as client:
                await client.patch(
                    f"{settings.monolith_url}/api/v1/sensors/{device_id}/value",
                    json={
                        "value": state.properties.get("value", 0) if state else 0,
                        "status": "active" if (state and state.is_on) else "inactive"
                    },
                    timeout=5.0
                )
        except Exception:
            # Log error but don't fail the command
            pass

        return CommandResponse(
            command_id=command_id,
            status="success",
            created_at=now,
            executed_at=now
        )

