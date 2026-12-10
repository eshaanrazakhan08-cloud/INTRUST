
import os
from pathlib import Path
from supabase.lib.client_options import SyncClientOptions

from dotenv import load_dotenv
from supabase import Client, create_client

# Load backend environment variables
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_PATH)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")





def get_supabase_client(access_token: str) -> Client:
    if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY:
        raise RuntimeError("Supabase configuration is missing.")

    if not access_token:
        raise ValueError("User access token is required.")

    options = SyncClientOptions(
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    client = create_client(
        SUPABASE_URL,
        SUPABASE_PUBLISHABLE_KEY,
        options=options
    )

    return client




def get_supabase_public_client() -> Client:
    """Create a Supabase client for public authentication."""
    if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY:
        raise RuntimeError("Supabase configuration is missing.")

    return create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)