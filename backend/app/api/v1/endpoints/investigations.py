
from fastapi import APIRouter, Depends, HTTPException

from backend.app.core.auth import get_current_user

router = APIRouter()


@router.get("/investigations")
def get_investigations(current_user: dict = Depends(get_current_user)):
    try:
        response = (
            current_user["client"]
            .table("investigations")
            .select("*")
            .eq("user_id", current_user["id"])
            .order("created_at", desc=True)
            .execute()
        )

        return {
            "total": len(response.data),
            "investigations": response.data
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve investigation history"
        )
