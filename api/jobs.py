"""Vercel Python serverless entrypoint for GET /jobs (and /api/jobs)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jobfeed.server import DEFAULT_DATA_PATH, make_handler
from jobfeed.feed import load

handler = make_handler(load(str(DEFAULT_DATA_PATH)))
