
import logging
from pathlib import PurePosixPath

from fastapi import APIRouter, Depends, HTTPException

from backend.app.core.auth import get_current_user

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/investigations")
def get_investigations(current_user: dict = Depends(get_current_user)):
    try:
        response = (
            current_user["client"]
            .table("investigations")
            .select(
                "id, reference_code, input_type, source_platform, "
                "status, risk_score, risk_level, summary, "
                "evidence_path, created_at"
            )
            .eq("user_id", current_user["id"])
            .order("created_at", desc=True)
            .execute()
        )

        investigations = response.data or []

        return {
            "total": len(investigations),
            "investigations": [
                {
                    "investigation_id": item["id"],
                    "reference_code": item.get("reference_code"),
                    "input_type": item["input_type"],
                    "source_platform": item.get("source_platform"),
                    "status": item["status"],
                    "risk_score": item.get("risk_score"),
                    "risk_level": item.get("risk_level"),
                    "summary": item.get("summary"),
                    "evidence_filename": (
                        PurePosixPath(item["evidence_path"]).name
                        if item.get("evidence_path")
                        else None
                    ),
                    "created_at": item["created_at"]
                }
                for item in investigations
            ]
        }

    except Exception as exc:
        logger.error(
            "Investigation history retrieval failed: %s",
            type(exc).__name__
        )
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve investigation history"
        )
