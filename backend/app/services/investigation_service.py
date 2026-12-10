
from pathlib import Path


def save_investigation(
    client,
    user_id: str,
    result: dict,
    input_type: str,
    source_platform: str | None = None,
    file_bytes: bytes | None = None,
    filename: str | None = None
):
    """Save an investigation and optionally upload its evidence."""

    investigation_id = result["investigation_id"]
    evidence_path = None

    # Upload evidence when a file is provided.
    if file_bytes is not None:
        if not filename:
            raise ValueError("Filename is required for evidence upload.")

        extension = Path(filename).suffix.lower()

        if input_type == "pdf":
            content_type = "application/pdf"
            safe_filename = "evidence.pdf"

        elif input_type == "image":
            content_types = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".bmp": "image/bmp",
                ".tif": "image/tiff",
                ".tiff": "image/tiff"
            }

            content_type = content_types.get(extension)

            if not content_type:
                raise ValueError("Unsupported evidence image format.")

            safe_filename = f"evidence{extension}"

        else:
            raise ValueError("Unsupported evidence type.")

        evidence_path = (
            f"{user_id}/{investigation_id}/{safe_filename}"
        )

        client.storage.from_("evidence").upload(
            evidence_path,
            file_bytes,
            file_options={
                "content-type": content_type,
                "upsert": "false"
            }
        )

    record = {
        "id": investigation_id,
        "user_id": user_id,
        "input_type": input_type,
        "source_platform": source_platform,
        "status": result["status"],
        "risk_score": result["risk_score"],
        "risk_level": result["risk_level"],
        "summary": result["summary"],
        "result": result,
        "evidence_path": evidence_path
    }

    try:
        response = (
            client.table("investigations")
            .insert(record)
            .execute()
        )

        return response.data[0] if response.data else None

    except Exception:
        # Avoid leaving an orphaned file if database insertion fails.
        if evidence_path:
            try:
                client.storage.from_("evidence").remove([evidence_path])
            except Exception:
                pass

        raise
