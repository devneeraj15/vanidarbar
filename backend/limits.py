"""Usage limits for the public site. Off when LIMIT_SECRET is not set, as in local use without Supabase."""
import hashlib
import os
import time
from collections import defaultdict, deque

import httpx
from fastapi import Request

from pipeline import PipelineError

FALLBACK_MAX, FALLBACK_SECONDS = 20, 600
_recent = defaultdict(deque)
_client = httpx.AsyncClient(timeout=4)


def _visitor(request: Request):
    """A hash of the visitor's IP, so no address is stored. Vercel sets x-forwarded-for itself."""
    forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    address = forwarded or (request.client.host if request.client else "unknown")
    return hashlib.sha256(f"{os.environ['LIMIT_SECRET']}:{address}".encode()).hexdigest()


def _fallback(visitor):
    """Used if Supabase is down: counts in this server's memory only."""
    now, times = time.monotonic(), _recent[visitor]
    while times and now - times[0] > FALLBACK_SECONDS:
        times.popleft()
    times.append(now)
    return "visitor" if len(times) > FALLBACK_MAX else "ok"


async def limit(request: Request):
    if not os.environ.get("LIMIT_SECRET"):
        if os.environ.get("VERCEL"):
            raise PipelineError("This site is not set up yet: LIMIT_SECRET is missing on the server.", 503)
        return
    visitor = _visitor(request)
    try:
        response = await _client.post(
            f"{os.environ['SUPABASE_URL']}/rest/v1/rpc/take_slot",
            headers={"apikey": os.environ["SUPABASE_KEY"]},
            json={"visitor": visitor, "secret": os.environ["LIMIT_SECRET"]})
        response.raise_for_status()
        verdict = response.json()
    except (httpx.HTTPError, KeyError, ValueError) as error:
        print(f"Supabase limiter unavailable, counting in memory: {type(error).__name__}")
        verdict = _fallback(visitor)
    if verdict == "visitor":
        raise PipelineError("The darbar needs a breather. You have used your turns; try again in about 10 minutes.", 429)
    if verdict == "site":
        raise PipelineError("The darbar is closed for today: the site has reached its daily limit.", 429)
