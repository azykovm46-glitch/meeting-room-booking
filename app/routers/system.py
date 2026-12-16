from fastapi import APIRouter

from app.schemas.system import HealthResponse


router = APIRouter(tags=["system"])


@router.get(
    "/health",
    response_model=HealthResponse,
    operation_id="healthCheck"
)
async def health_check():
    return HealthResponse(status="ok")