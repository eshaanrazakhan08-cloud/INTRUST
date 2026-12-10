
from json import JSONDecodeError
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from starlette.datastructures import UploadFile

from backend.app.core.auth import get_current_user
from backend.app.schemas.analyze import AnalyzeTextRequest
from backend.app.services.analysis_service import (
    run_analysis,
    run_file_analysis,
    MAX_FILE_SIZE,
)
from backend.app.services.investigation_service import save_investigation


router = APIRouter()

MAX_MULTIPART_OVERHEAD = 1024 * 1024  # 1 MB


def validate_file_signature(
    input_type: str,
    filename: str,
    file_bytes: bytes
) -> None:
    """Verify uploaded file contents against its declared type."""

    extension = Path(filename).suffix.lower()

    if input_type == "pdf":
        if extension != ".pdf" or not file_bytes.startswith(b"%PDF-"):
            raise ValueError("Uploaded file is not a valid PDF.")

    elif input_type == "image":
        image_signatures = {
            ".png": (b"\x89PNG\r\n\x1a\n",),
            ".jpg": (b"\xff\xd8\xff",),
            ".jpeg": (b"\xff\xd8\xff",),
            ".bmp": (b"BM",),
            ".tif": (b"II*\x00", b"MM\x00*"),
            ".tiff": (b"II*\x00", b"MM\x00*"),
        }

        signatures = image_signatures.get(extension)

        if not signatures:
            raise ValueError("Unsupported image format.")

        if not any(file_bytes.startswith(sig) for sig in signatures):
            raise ValueError(
                "File content does not match its image extension."
            )

    else:
        raise ValueError("Unsupported file type.")


@router.post(
    "/analyze",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "required": ["input_type", "content"],
                        "properties": {
                            "input_type": {
                                "type": "string",
                                "enum": ["text", "url"]
                            },
                            "content": {
                                "type": "string",
                                "minLength": 1,
                                "maxLength": 100000
                            },
                            "source_platform": {
                                "type": "string"
                            }
                        }
                    }
                },
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": ["input_type", "file"],
                        "properties": {
                            "input_type": {
                                "type": "string",
                                "enum": ["image", "pdf"]
                            },
                            "file": {
                                "type": "string",
                                "format": "binary"
                            },
                            "source_platform": {
                                "type": "string"
                            }
                        }
                    }
                }
            }
        }
    }
)
async def analyze(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    content_type = request.headers.get("content-type", "")

    # Text and URL analysis
    if content_type.startswith("application/json"):
        try:
            payload = await request.json()
            data = AnalyzeTextRequest.model_validate(payload)

            result = run_analysis(
                input_type=data.input_type,
                content=data.content
            )

            saved_record = save_investigation(
                client=current_user["client"],
                user_id=current_user["id"],
                result=result,
                input_type=data.input_type,
                source_platform=data.source_platform
            )

            if saved_record:
                result["reference_code"] = saved_record["reference_code"]

            return result

        except ValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=exc.errors()
            )
        except JSONDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Invalid JSON request"
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail=str(exc)
            )

    # Image and PDF uploads
    elif content_type.startswith("multipart/form-data"):

        content_length = request.headers.get("content-length")

        if content_length:
            try:
                if int(content_length) > MAX_FILE_SIZE + MAX_MULTIPART_OVERHEAD:
                    raise HTTPException(
                        status_code=413,
                        detail="Upload request exceeds the allowed size."
                    )
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid Content-Length header."
                )

        try:
            form = await request.form(max_files=1, max_fields=2)
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Invalid multipart upload."
            )

        input_type = form.get("input_type")
        uploaded_file = form.get("file")

        if input_type not in {"image", "pdf"}:
            raise HTTPException(
                status_code=400,
                detail="input_type must be image or pdf"
            )

        if not isinstance(uploaded_file, UploadFile):
            raise HTTPException(
                status_code=400,
                detail="Please upload a file using the file field"
            )

        try:
            filename = uploaded_file.filename or ""

            file_bytes = await uploaded_file.read(MAX_FILE_SIZE + 1)

            if len(file_bytes) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="File size exceeds the 10 MB limit."
                )

            validate_file_signature(
                input_type=input_type,
                filename=filename,
                file_bytes=file_bytes
            )

            result = run_file_analysis(
                input_type=input_type,
                file_bytes=file_bytes,
                filename=filename
            )

            saved_record = save_investigation(
                client=current_user["client"],
                user_id=current_user["id"],
                result=result,
                input_type=input_type,
                source_platform=form.get("source_platform"),
                file_bytes=file_bytes,
                filename=filename
            )

            if saved_record:
                result["reference_code"] = saved_record["reference_code"]

            return result

        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail=str(exc)
            )
        finally:
            await uploaded_file.close()

    else:
        raise HTTPException(
            status_code=415,
            detail="Use application/json or multipart/form-data"
        )
