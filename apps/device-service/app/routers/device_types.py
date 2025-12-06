from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.device import DeviceType
from app.models.schemas import DeviceTypeCreate, DeviceTypeResponse
from app.repositories.device_type_repository import DeviceTypeRepository

router = APIRouter()


@router.get("/device-types", response_model=list[DeviceTypeResponse])
async def get_device_types(db: AsyncSession = Depends(get_db)):
    """Get all device types"""
    repo = DeviceTypeRepository(db)
    device_types = await repo.get_all()
    return [
        DeviceTypeResponse(
            id=dt.id,
            name=dt.name,
            code=dt.code,
            description=dt.description,
            category=dt.category,
            icon=dt.icon,
            created_at=dt.created_at
        )
        for dt in device_types
    ]


@router.post(
    "/device-types",
    response_model=DeviceTypeResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_device_type(
    data: DeviceTypeCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new device type"""
    repo = DeviceTypeRepository(db)

    # Check if code already exists
    existing = await repo.get_by_code(data.code)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"error": "CONFLICT", "message": f"Device type with code '{data.code}' already exists"}
        )

    device_type = DeviceType(
        name=data.name,
        code=data.code,
        description=data.description,
        category=data.category,
        icon=data.icon
    )

    created = await repo.create(device_type)
    return DeviceTypeResponse(
        id=created.id,
        name=created.name,
        code=created.code,
        description=created.description,
        category=created.category,
        icon=created.icon,
        created_at=created.created_at
    )

