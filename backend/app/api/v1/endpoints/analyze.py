
from fastapi import Depends
from backend.app.core.auth import get_current_user
from backend.app.services.investigation_service import save_investigation
from json import JSONDecodeError

from fastapi import APIRouter, HTTPException, Request
from pydantic import ValidationError
from starlette.datastructures import UploadFile

from backend.app.schemas.analyze import AnalyzeTextRequest
from backend.app.services.analysis_service import (
    run_analysis,
    run_file_analysis,
    MAX_FILE_SIZE
)

router = APIRouter()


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

    # Handle text and URL requests
    if content_type.startswith("application/json"):
        try:
            payload = await request.json()
            data = AnalyzeTextRequest.model_validate(payload)

            result = run_analysis(
                input_type=data.input_type,
                content=data.content
            )

            save_investigation(
                client=current_user["client"],
                user_id=current_user["id"],
                result=result,
                input_type=data.input_type,
                source_platform=data.source_platform
            )

            return result

        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors())
        except JSONDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Invalid JSON request"
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    # Handle image and PDF uploads
    elif content_type.startswith("multipart/form-data"):
        form = await request.form()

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
            file_bytes = await uploaded_file.read(MAX_FILE_SIZE + 1)

            result = run_file_analysis(
                input_type=input_type,
                file_bytes=file_bytes,
                filename=uploaded_file.filename or ""
            )

            save_investigation(
                client=current_user["client"],
                user_id=current_user["id"],
                result=result,
                input_type=input_type,
                source_platform=form.get("source_platform")
            )

            return result

        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        finally:
            await uploaded_file.close()

    else:
        raise HTTPException(
            status_code=415,
            detail="Use application/json or multipart/form-data"
        )
