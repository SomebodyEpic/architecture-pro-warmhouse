import uuid
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class DeviceStatus(str, PyEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"
    MAINTENANCE = "maintenance"


class DeviceCategory(str, PyEnum):
    CLIMATE = "climate"
    LIGHTING = "lighting"
    SECURITY = "security"
    GATES = "gates"
    SENSORS = "sensors"


class DeviceType(Base):
    __tablename__ = "device_types"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), nullable=False)
    code = Column(String(30), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    category = Column(Enum(DeviceCategory), nullable=False)
    icon = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    devices = relationship("Device", back_populates="device_type")


class Device(Base):
    __tablename__ = "devices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    type_id = Column(UUID(as_uuid=True), ForeignKey("device_types.id"), nullable=False)
    house_id = Column(UUID(as_uuid=True), nullable=False)
    room_id = Column(UUID(as_uuid=True), nullable=True)
    name = Column(String(100), nullable=False)
    serial_number = Column(String(100), nullable=False, unique=True)
    manufacturer = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)
    firmware_version = Column(String(50), nullable=True)
    status = Column(Enum(DeviceStatus), default=DeviceStatus.INACTIVE, nullable=False)
    is_online = Column(Boolean, default=False, nullable=False)
    last_seen_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, onupdate=datetime.utcnow, nullable=True)

    device_type = relationship("DeviceType", back_populates="devices")
    state = relationship("DeviceState", back_populates="device", uselist=False)


class DeviceState(Base):
    __tablename__ = "device_states"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id"), nullable=False, unique=True)
    is_on = Column(Boolean, default=False, nullable=False)
    properties = Column(JSON, default=dict, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    device = relationship("Device", back_populates="state")

