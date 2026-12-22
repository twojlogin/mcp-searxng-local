from __future__ import annotations

import os
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

SEARXNG_URL = os.environ.get("SEARXNG_URL", "http://127.0.0.1:8888").rstrip("/")

mcp = FastMCP("searxng-local")


def _normalize_results(data: dict[str, Any], max_results: int) -> list[dict[str, Any]]:
    results = []
    for item in data.get("results", [])[:max_results]:
        content = (item.get("content") or "").strip()
        if len(content) > 500:
            content = content[:497] + "..."
        entry: dict[str, Any] = {
            "title": (item.get("title") or "").strip(),
            "url": item.get("url") or "",
            "content": content,
            "engine": item.get("engine") or "",
        }
        score = item.get("score")
        if score is not None:
            entry["score"] = score
        results.append(entry)
    return results


async def _get_json(path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.get(f"{SEARXNG_URL}{path}", params=params)
        resp.raise_for_status()
        data = resp.json()
    if not isinstance(data, dict):
        return {"data": data}
    return data


@mcp.tool()
async def web_search(
    query: str,
    categories: str | None = None,
    engines: str | None = None,
    language: str = "auto",
    pageno: int = 1,
    time_range: str | None = None,
    safesearch: int = 0,
    max_results: int = 10,
) -> dict[str, Any]:
    """Search the web using a local SearXNG instance.

    Args:
        query: Search query.
        categories: Comma-separated SearXNG categories (e.g. "general", "news", "images").
        engines: Comma-separated engines to use (e.g. "duckduckgo,google").
        language: Language code (default: "auto").
        pageno: Result page number (default: 1).
        time_range: Optional time filter: "day", "month", or "year".
        safesearch: Safe search level: 0=off, 1=moderate, 2=strict (default: 0).
        max_results: Maximum number of results to return (default: 10).
    """
    params: dict[str, Any] = {
        "q": query,
        "format": "json",
        "language": language,
        "pageno": pageno,
        "safesearch": safesearch,
    }
    if categories:
        params["categories"] = categories
    if engines:
        params["engines"] = engines
    if time_range:
        params["time_range"] = time_range

    try:
        data = await _get_json("/search", params=params)
    except httpx.ConnectError:
        return {
            "error": f"Cannot connect to SearXNG at {SEARXNG_URL}. Is it running? (try: sx)",
            "query": query,
            "results": [],
        }
    except httpx.HTTPStatusError as e:
        return {
            "error": f"SearXNG returned HTTP {e.response.status_code}",
            "query": query,
            "results": [],
        }
    except Exception as e:
        return {"error": str(e), "query": query, "results": []}

    results = _normalize_results(data, max_results=max_results)
    out: dict[str, Any] = {
        "query": query,
        "number_of_results": data.get("number_of_results"),
        "results": results,
    }
    suggestions = data.get("suggestions")
    if suggestions:
        out["suggestions"] = suggestions[:10]
    answers = data.get("answers")
    if answers:
        out["answers"] = answers[:5]
    return out


@mcp.tool()
async def list_engines(
    categories: str | None = None,
    enabled_only: bool = True,
) -> dict[str, Any]:
    """List SearXNG engines and categories from the local instance.

    Args:
        categories: Optional comma-separated category filter (e.g. "general,news").
        enabled_only: Return only enabled engines (default: true).
    """
    try:
        data = await _get_json("/config")
    except httpx.ConnectError:
        return {
            "error": f"Cannot connect to SearXNG at {SEARXNG_URL}. Is it running? (try: sx)",
            "engines": [],
            "categories": [],
        }
    except httpx.HTTPStatusError as e:
        return {
            "error": f"SearXNG returned HTTP {e.response.status_code}",
            "engines": [],
            "categories": [],
        }
    except Exception as e:
        return {"error": str(e), "engines": [], "categories": []}

    wanted = None
    if categories:
        wanted = {c.strip().lower() for c in categories.split(",") if c.strip()}

    engines = []
    for eng in data.get("engines", []):
        if not isinstance(eng, dict):
            continue
        if enabled_only and not eng.get("enabled"):
            continue
        cats = eng.get("categories", []) or []
        if wanted and not (set(c.lower() for c in cats) & wanted):
            continue
        engines.append(
            {
                "name": eng.get("name", ""),
                "categories": cats,
                "enabled": bool(eng.get("enabled")),
            }
        )

    return {
        "instance": SEARXNG_URL,
        "categories": data.get("categories", []),
        "engines": engines,
        "count": len(engines),
    }


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
