import os
from pathlib import Path
from dotenv import load_dotenv

# Root directory proyek
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment
load_dotenv(BASE_DIR / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError(
        "SUPABASE_URL atau SUPABASE_KEY belum diatur di .env"
    )
