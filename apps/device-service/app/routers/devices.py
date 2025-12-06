from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.device import DeviceStatus
from app.models.schemas import (
    DeviceCreate,
    DeviceUpdate,
    DeviceResponse,
    DeviceListResponse,
    DeviceStateResponse,
    DeviceCommandRequest,
    CommandResponse,
    PaginationInfo,
    ErrorResponse
)
from app.services.device_service import DeviceService

router = APIRouter()


@router.get(
    "/devices",
    response_model=DeviceListResponse,
    responses={500: {"model": ErrorResponse}}
)
async def get_devices(
    house_id: Optional[UUID] = Query(None),
    device_type: Optional[str] = Query(None, alias="type"),
    status: Optional[DeviceStatus] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Get list of devices with optional filtering"""
    service = DeviceService(db)
    devices, total = await service.get_devices(
        house_id=house_id,
        device_type=device_type,
        status=status,
        page=page,
        limit=limit
    )

    return DeviceListResponse(
        data=[
            DeviceResponse(
                id=d.id,
                name=d.name,
                type_id=d.type_id,
                type=d.device_type.code if d.device_type else None,
                house_id=d.house_id,
                room_id=d.room_id,
                serial_number=d.serial_number,
                manufacturer=d.manufacturer,
                model=d.model,
                firmware_version=d.firmware_version,
                status=d.status,
                is_online=d.is_online,
                last_seen_at=d.last_seen_at,
                created_at=d.created_at,
                updated_at=d.updated_at
            )
            for d in devices
        ],
        pagination=PaginationInfo(page=page, limit=limit, total=total)
    )


@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        409: {"model": ErrorResponse}
    }
)
async def create_device(
    data: DeviceCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register a new device"""
    service = DeviceService(db)
    try:
        device = await service.create_device(data)
        return DeviceResponse(
            id=device.id,
            name=device.name,
            type_id=device.type_id,
            type=device.device_type.code if device.device_type else None,
            house_id=device.house_id,
            room_id=device.room_id,
            serial_number=device.serial_number,
            manufacturer=device.manufacturer,
            model=device.model,
            firmware_version=device.firmware_version,
            status=device.status,
            is_online=device.is_online,
            last_seen_at=device.last_seen_at,
            created_at=device.created_at,
            updated_at=device.updated_at
        )
    except ValueError as e:
        if "already exists" in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"error": "CONFLICT", "message": str(e)}
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "VALIDATION_ERROR", "message": str(e)}
        )


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"model": ErrorResponse}}
)
async def get_device(
    device_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get device by ID"""
    service = DeviceService(db)
    device = await service.get_device(device_id)

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NOT_FOUND", "message": "Device not found"}
        )

    return DeviceResponse(
        id=device.id,
        name=device.name,
        type_id=device.type_id,
        type=device.device_type.code if device.device_type else None,
        house_id=device.house_id,
        room_id=device.room_id,
        serial_number=device.serial_number,
        manufacturer=device.manufacturer,
        model=device.model,
        firmware_version=device.firmware_version,
        status=device.status,
        is_online=device.is_online,
        last_seen_at=device.last_seen_at,
        created_at=device.created_at,
        updated_at=device.updated_at
    )


@router.put(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"model": ErrorResponse}}
)
async def update_device(
    device_id: UUID,
    data: DeviceUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update device information"""
    service = DeviceService(db)
    device = await service.update_device(device_id, data)

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NOT_FOUND", "message": "Device not found"}
        )

    return DeviceResponse(
        id=device.id,
        name=device.name,
        type_id=device.type_id,
        type=device.device_type.code if device.device_type else None,
        house_id=device.house_id,
        room_id=device.room_id,
        serial_number=device.serial_number,
        manufacturer=device.manufacturer,
        model=device.model,
        firmware_version=device.firmware_version,
        status=device.status,
        is_online=device.is_online,
        last_seen_at=device.last_seen_at,
        created_at=device.created_at,
        updated_at=device.updated_at
    )


@router.delete(
    "/devices/{device_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ErrorResponse}}
)
async def delete_device(
    device_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a device"""
    service = DeviceService(db)
    deleted = await service.delete_device(device_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NOT_FOUND", "message": "Device not found"}
        )


@router.get(
    "/devices/{device_id}/state",
    response_model=DeviceStateResponse,
    responses={404: {"model": ErrorResponse}}
)
async def get_device_state(
    device_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get current device state"""
    service = DeviceService(db)
    state = await service.get_device_state(device_id)

    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NOT_FOUND", "message": "Device state not found"}
        )

    return DeviceStateResponse(
        device_id=state.device_id,
        is_on=state.is_on,
        properties=state.properties or {},
        updated_at=state.updated_at
    )


@router.post(
    "/devices/{device_id}/commands",
    response_model=CommandResponse,
    status_code=status.HTTP_202_ACCEPTED,
    responses={404: {"model": ErrorResponse}}
)
async def send_command(
    device_id: UUID,
    command: DeviceCommandRequest,
    db: AsyncSession = Depends(get_db)
):
    """Send command to device"""
    service = DeviceService(db)
    try:
        result = await service.send_command(device_id, command)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NOT_FOUND", "message": str(e)}
        )

