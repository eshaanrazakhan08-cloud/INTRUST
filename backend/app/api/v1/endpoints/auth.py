from fastapi import APIRouter, HTTPException

from backend.app.schemas.auth import LoginRequest
from backend.app.core.supabase_client import get_supabase_public_client

router = APIRouter()


@router.post("/login")
def login(request: LoginRequest):
    try:
        client = get_supabase_public_client()

        response = client.auth.sign_in_with_password({
            "email": request.email,
            "password": request.password
        })

        if not response.session:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        return {
            "access_token": response.session.access_token,
            "token_type": "bearer",
            "expires_in": response.session.expires_in,
            "user": {
                "id": response.user.id,
                "email": response.user.email
            }
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Login failed. Check your credentials."
        )