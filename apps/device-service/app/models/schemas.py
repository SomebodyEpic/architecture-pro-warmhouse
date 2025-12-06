from datetime import datetime
from typing import Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from app.models.device import DeviceStatus, DeviceCategory


class DeviceTypeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    code: str = Field(..., min_length=1, max_length=30)
    description: Optional[str] = None
    category: DeviceCategory
    icon: Optional[str] = None


class DeviceTypeCreate(DeviceTypeBase):
    pass


class DeviceTypeResponse(DeviceTypeBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class DeviceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    type_id: UUID
    house_id: UUID
    room_id: Optional[UUID] = None
    serial_number: str = Field(..., min_length=1, max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)


class DeviceCreate(DeviceBase):
    pass


class DeviceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    room_id: Optional[UUID] = None
    status: Optional[DeviceStatus] = None


class DeviceResponse(BaseModel):
    id: UUID
    name: str
    type_id: UUID
    type: Optional[str] = None
    house_id: UUID
    room_id: Optional[UUID]
    serial_number: str
    manufacturer: Optional[str]
    model: Optional[str]
    firmware_version: Optional[str]
    status: DeviceStatus
    is_online: bool
    last_seen_at: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class DeviceListResponse(BaseModel):
    data: list[DeviceResponse]
    pagination: "PaginationInfo"


class PaginationInfo(BaseModel):
    page: int
    limit: int
    total: int


class DeviceStateResponse(BaseModel):
    device_id: UUID
    is_on: bool
    properties: dict[str, Any]
    updated_at: datetime

    class Config:
        from_attributes = True


class DeviceCommandRequest(BaseModel):
    command_type: str = Field(..., description="Type of command to execute")
    parameters: Optional[dict[str, Any]] = None


class CommandResponse(BaseModel):
    command_id: str
    status: str
    created_at: datetime
    executed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class ErrorResponse(BaseModel):
    error: str
    message: str
    details: Optional[dict[str, Any]] = None

