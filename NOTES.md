- What broke:
  1. `normalize_city` looked up raw mixed-case input against lowercase `CITY_ALIASES` keys, so `"Bangalore"` missed `"Bengaluru"`.
  2. `min_years` returned `nums[-1]` (the max year in `"0-2 yrs"` / `"1-3 years"`), filtering out fresher ranges.
  3. `dedupe` compared raw case-sensitive `(company, title, city)`, keeping casing/alias duplicates.
- What I changed:
  - Lowercased the lookup key in `normalize_city`, used `min(int(n) for n in nums)` in `min_years`, and normalized `(company, title, normalize_city(city))` case-insensitively in `dedupe`.
  - Added `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py` (sorted newest first) and `GET /jobs` in `server.py` (stdlib `http.server`, zero external runtime deps).
- What I threw away / limits:
  - Skipped adding FastAPI/Flask to keep the server zero-dependency; not deployed to a live host yet.
