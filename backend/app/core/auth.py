
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.app.core.supabase_client import get_supabase_client

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    access_token = credentials.credentials

    try:
        client = get_supabase_client(access_token)
        response = client.auth.get_user(access_token)

        if not response.user:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

        return {
            "id": response.user.id,
            "client": client
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("AUTH DEBUG ERROR:", type(exc).__name__)
        print("AUTH DEBUG MESSAGE:", str(exc))

        raise HTTPException(
            status_code=401,
            detail="Authentication failed or token expired"
        )
