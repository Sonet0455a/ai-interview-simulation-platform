"""Async adapters for live search providers with one normalized response model."""

from __future__ import annotations

import asyncio
from typing import Any

import httpx

from config import Settings, settings
from models import SearchResult, SourceReference, Track
from domain_packs import DOMAIN_PACKS


class SearchUnavailableError(RuntimeError):
    """Raised when no live-search provider is configured or a provider fails."""


def available_providers(config: Settings = settings) -> list[str]:
    ready = []
    if config.tavily_api_key:
        ready.append("tavily")
    if config.serpapi_api_key:
        ready.append("serpapi")
    if config.google_api_key and config.google_cse_id:
        ready.append("google")
    if config.search_provider != "auto":
        return [provider for provider in ready if provider == config.search_provider]
    return ready


async def search_track(
    track: Track,
    query: str | None = None,
    *,
    config: Settings = settings,
) -> SearchResult:
    providers = available_providers(config)
    if not providers:
        raise SearchUnavailableError(
            "Live search is not configured. Add TAVILY_API_KEY, SERPAPI_API_KEY, "
            "or GOOGLE_API_KEY with GOOGLE_CSE_ID to the app environment."
        )
    search_query = query or DOMAIN_PACKS[track].search_hint
    errors: list[str] = []
    async with httpx.AsyncClient(timeout=config.search_timeout_seconds) as client:
        for provider in providers:
            try:
                sources = await _fetch(provider, search_query, client, config)
                if sources:
                    return SearchResult(query=search_query, provider=provider, sources=sources)
                errors.append(f"{provider}: no results")
            except (httpx.HTTPError, ValueError, KeyError) as exc:
                errors.append(f"{provider}: {exc}")
    raise SearchUnavailableError("Live search failed (" + "; ".join(errors) + ")")


async def _fetch(provider: str, query: str, client: httpx.AsyncClient, config: Settings) -> list[SourceReference]:
    if provider == "tavily":
        return await _tavily(query, client, config)
    if provider == "serpapi":
        return await _serpapi(query, client, config)
    if provider == "google":
        return await _google(query, client, config)
    raise ValueError(f"Unsupported search provider: {provider}")


async def _tavily(query: str, client: httpx.AsyncClient, config: Settings) -> list[SourceReference]:
    response = await client.post(
        "https://api.tavily.com/search",
        json={
            "api_key": config.tavily_api_key.get_secret_value(),
            "query": query,
            "search_depth": "basic",
            "max_results": config.max_search_results,
        },
    )
    response.raise_for_status()
    payload: dict[str, Any] = response.json()
    return [
        SourceReference(
            title=item.get("title") or item["url"],
            url=item["url"],
            snippet=item.get("content", ""),
            published_at=item.get("published_date"),
        )
        for item in payload.get("results", [])
        if item.get("url")
    ]


async def _serpapi(query: str, client: httpx.AsyncClient, config: Settings) -> list[SourceReference]:
    response = await client.get(
        "https://serpapi.com/search.json",
        params={
            "engine": "google",
            "q": query,
            "api_key": config.serpapi_api_key.get_secret_value(),
            "num": config.max_search_results,
        },
    )
    response.raise_for_status()
    payload: dict[str, Any] = response.json()
    return [
        SourceReference(title=item.get("title") or item["link"], url=item["link"], snippet=item.get("snippet", ""))
        for item in payload.get("organic_results", [])
        if item.get("link")
    ]


async def _google(query: str, client: httpx.AsyncClient, config: Settings) -> list[SourceReference]:
    response = await client.get(
        "https://www.googleapis.com/customsearch/v1",
        params={
            "key": config.google_api_key.get_secret_value(),
            "cx": config.google_cse_id,
            "q": query,
            "num": config.max_search_results,
        },
    )
    response.raise_for_status()
    payload: dict[str, Any] = response.json()
    return [
        SourceReference(title=item.get("title") or item["link"], url=item["link"], snippet=item.get("snippet", ""))
        for item in payload.get("items", [])
        if item.get("link")
    ]


def run_async(awaitable: Any) -> Any:
    """Run an async operation from Streamlit's synchronous rerun context."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(awaitable)
    raise RuntimeError("The Streamlit entry point already has an active event loop.")
