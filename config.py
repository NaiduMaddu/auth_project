"""
Loads environment variables and initializes a single shared Supabase client.
Nothing else in the app should call create_client() directly - import `supabase`
from here so there's exactly one client instance.
"""
import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
PORT = int(os.environ.get("PORT", 8000))

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError(
        "SUPABASE_URL and SUPABASE_KEY must be set in your .env file. "
        "Copy .env.example to .env and fill in your project's values."
    )

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
