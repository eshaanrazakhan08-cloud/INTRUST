
from fastapi import APIRouter, HTTPException

from backend.app.schemas.auth import LoginRequest, RegisterRequest
from backend.app.core.supabase_client import get_supabase_public_client

router = APIRouter()


@router.post("/register")
def register(request: RegisterRequest):
    try:
        client = get_supabase_public_client()

        response = client.auth.sign_up({
            "email": request.email,
            "password": request.password
        })

        if not response.user:
            raise HTTPException(
                status_code=400,
                detail="Registration could not be completed."
            )

        session = response.session

        return {
            "message": (
                "Registration successful. You can now log in."
                if session
                else "Registration received. Please verify your email before logging in."
            ),
            "email_confirmation_required": session is None,
            "access_token": session.access_token if session else None,
            "token_type": "bearer" if session else None,
            "user": {
                "id": response.user.id,
                "email": response.user.email
            }
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Registration failed. Check your details or try again."
        )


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
