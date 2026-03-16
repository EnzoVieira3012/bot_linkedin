from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health"])

@router.head("/")
def health_check():
    return {"status": "ok"}
