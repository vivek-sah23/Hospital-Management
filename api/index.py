"""Vercel entry point.

Vercel serves frontend/ from its CDN and runs this Flask app as a serverless
function for /api only (see vercel.json). Only /tmp is writable there,
so the live demo keeps its SQLite database in /tmp and fills it with demo data on
a cold start. Data resets whenever the function restarts.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

if os.getenv("VERCEL"):
    os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/hospital.db")
    os.environ.setdefault("EXPORT_DIR", "/tmp/exports")

from app.main import app  # noqa: E402

if os.getenv("VERCEL") and os.getenv("SEED_DEMO", "1") == "1":
    from scripts.seed_demo import run as seed_demo  # noqa: E402

    seed_demo()
