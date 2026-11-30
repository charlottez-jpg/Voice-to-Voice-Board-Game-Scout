"""Brave Search adapter. Search snippets are evidence candidates, not verified offers."""
import os, json, time, uuid, re, html, threading
from collections import OrderedDict
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Annotated
import httpx
from pydantic import Field

# Recognized retailers provide a safe search option when a listing URL is masked.
RETAILERS = {
    "Amazon": "amazon.com",
    "Board Game Oracle": "boardgameoracle.com",
    "The Board Bard": "shop.theboardbard.com",
    "By The Board": "bytheboardgames.com",
    "Miniature Market": "miniaturemarket.com",
    "Zatu Games": "zatu.com",
    "Game Nerdz": "gamenerdz.com",
    "Cardhaus": "cardhaus.com",
    "Fantasy Flight Games": "fantasyflightgames.com",
    "Asmodee": "store.asmodee.com",
}


class WebSearch:
    def __init__(self, root, api_key=None, ttl=120, min_interval=1.1, max_cache=128):
        self.root = root
        self.api_key = api_key if api_key is not None else os.getenv("BRAVE_SEARCH_API_KEY", "")
        self.ttl = ttl
        self.min_interval = min_interval
        self.max_cache = max_cache
        self.cache = OrderedDict()
        self.last_request = float("-inf")
        self.lock = threading.RLock()

    def search(self, query, count=5):
        if not isinstance(query, str) or not query.strip() or len(query)>600 or len(query.split())>75:
            raise ValueError("query must contain 1-600 characters and at most 75 words")
        if type(count) is not int or not 1 <= count <= 10:
            raise ValueError("count must be an integer from 1 to 10")
        query = " ".join(query.split())
        request_id = str(uuid.uuid4())
        audit = {"request_id": request_id, "tool": "web.search",
                 "timestamp": datetime.now(timezone.utc).isoformat(),
                 "arguments": {"query": query, "count": count}}
        start = time.monotonic()
        try:
            with self.lock:
                cache_key = (query.casefold(), count)
                cached = self.cache.get(cache_key)
                now = time.monotonic()
                if cached and now-cached[0] < self.ttl:
                    self.cache.move_to_end(cache_key)
                    payload = dict(cached[1], cache_hit=True, request_id=request_id)
                else:
                    if cached:
                        del self.cache[cache_key]
                    if not self.api_key:
                        raise RuntimeError("Missing BRAVE_SEARCH_API_KEY. Configure it before live search.")
                    remaining = self.min_interval-(now-self.last_request)
                    if remaining > 0:
                        raise RuntimeError(f"Local search rate limit: retry after {remaining:.2f} seconds.")
                    self.last_request = now
                    try:
                        response = httpx.get(
                            "https://api.search.brave.com/res/v1/web/search",
                            headers={"X-Subscription-Token": self.api_key, "Accept": "application/json"},
                            params={"q":query, "count":count, "country":"US", "search_lang":"en",
                                    "safesearch":"moderate"},
                            timeout=20.0, follow_redirects=False)
                    except httpx.HTTPError:
                        raise RuntimeError("Search provider network request failed.") from None
                    if response.status_code == 429:
                        raise RuntimeError("Search provider rate limit reached; retry later.")
                    if response.status_code != 200:
                        raise RuntimeError(f"Search provider returned HTTP {response.status_code}.")
                    try:
                        data = response.json()
                    except ValueError:
                        raise RuntimeError("Search provider returned invalid JSON.") from None
                    if not isinstance(data, dict) or not isinstance(data.get("web", {}), dict):
                        raise RuntimeError("Search provider returned an invalid web response.")
                    rows = data.get("web", {}).get("results", [])
                    if not isinstance(rows, list):
                        raise RuntimeError("Search provider returned an invalid result list.")
                    results, seen = [], set()
                    for item in rows:
                        if not isinstance(item, dict):
                            continue
                        url = item.get("url")
                        title = item.get("title")
                        if not isinstance(url, str) or not isinstance(title, str):
                            continue
                        parsed = urlparse(url)
                        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or url in seen:
                            continue
                        snippet = item.get("description") or ""
                        if not isinstance(snippet, str):
                            snippet = ""
                        seen.add(url)
                        host = parsed.hostname.removeprefix("www.")
                        retailer = next((label for label, domain in RETAILERS.items() if host == domain), "")
                        results.append({"title":html.unescape(re.sub("<[^>]*>", "", title)),
                                        "url":url, "retailer": retailer,
                                        "snippet":html.unescape(re.sub("<[^>]*>", "", snippet)),
                                        "price":None, "availability":None})
                        if len(results) >= count:
                            break
                    payload = {"request_id":request_id, "provider":"brave",
                               "retrieved_at":datetime.now(timezone.utc).isoformat(),
                               "results":results, "count":len(results), "cache_hit":False,
                               "warnings":["Search snippets may be stale.",
                                           "Price, availability and product identity require verification."]}
                    self.cache[cache_key] = (time.monotonic(), payload)
                    while len(self.cache)>self.max_cache:
                        self.cache.popitem(last=False)
                audit.update(status="ok", response=payload, sources=[r["url"] for r in payload["results"]])
                return payload
        except Exception as exc:
            audit.update(status="error", error_type=type(exc).__name__, error=str(exc))
            raise
        finally:
            audit["elapsed_ms"] = round((time.monotonic()-start)*1000, 2)
            (self.root/"artifacts").mkdir(parents=True, exist_ok=True)
            with (self.root/"artifacts/mcp_requests.jsonl").open("a") as f:
                f.write(json.dumps(audit)+"\n")

def register_web_tool(mcp, root):
    adapter = WebSearch(root)
    @mcp.tool(name="web.search")
    def web_search(
        query: Annotated[str, Field(min_length=1,max_length=600)],
        count: Annotated[int, Field(ge=1,le=10)] = 5,
    ) -> dict:
        """Search live web results via Brave. Returns title, URL, snippet and retrieval time.
        Cached 120 seconds; limited to one upstream request per 1.1 seconds per process.
        Does not verify product matches, current prices or stock; those fields remain null.
        Requires BRAVE_SEARCH_API_KEY in the server environment.
        """
        return adapter.search(query, count)
    return adapter
