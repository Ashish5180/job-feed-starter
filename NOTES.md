# Notes

- **Root causes:** `normalize_city` checked `CITY_ALIASES` before lowercasing, `min_years` took `nums[-1]` instead of the minimum (dropping `"0-2 yrs"` and `"1-3 years"` fresher posts), and `dedupe` used case-sensitive raw strings while ignoring `?utm_*` tracking params.
- **Backend:** Fixed all three bugs in `jobfeed/feed.py`, added `search(jobs, city, role_contains, fresher_only)` sorted newest first, and exposed `GET /jobs` via stdlib `jobfeed/server.py`.
- **Frontend:** Added a zero-build, mobile-first `index.html` mirroring the cleaner on `data/jobs.json` with live city counts, 20-item incremental pagination, URL-synced filters, and dark mode.
- **Verification:** Added `pyproject.toml` (`pythonpath = ["."]`) and `tests/test_search.py` while leaving `tests/test_feed.py` untouched; all 6 tests pass.
- **What I threw away:** Skipped FastAPI/Flask and React/Next.js—stdlib `http.server` and vanilla HTML/JS cover 164 items with zero runtime dependencies, zero cold starts, and static GitHub Pages deployment (would upgrade only for server-side pagination or auth).
