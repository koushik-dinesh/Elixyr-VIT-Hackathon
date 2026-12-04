"""
Clash of Clans REST API client.
API key lives server-side only — never transmitted to mobile.
CoC API does NOT provide: live raid frames, exact building positions,
current resources, or builder timers. Use observed/confirmed values only.
"""
import httpx
import logging
import asyncio
from typing import Optional
from datetime import datetime
from ..config import get_settings
from ..schemas.player import PlayerProfile, TroopInfo, HeroInfo, SpellInfo

logger = logging.getLogger(__name__)

COC_BASE_URL = "https://api.clashofclans.com/v1"
CACHE_TTL_SECONDS = 300  # 5 min
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 1.0

_cache: dict = {}


def _is_cache_fresh(key: str) -> bool:
    if key not in _cache:
        return False
    cached_at = _cache[key].get("_cached_at", 0)
    return (datetime.utcnow().timestamp() - cached_at) < CACHE_TTL_SECONDS


def _cache_set(key: str, value) -> None:
    _cache[key] = {"data": value, "_cached_at": datetime.utcnow().timestamp()}


def _encode_tag(tag: str) -> str:
    return tag.lstrip("#").replace("#", "%23")


async def _get(path: str) -> Optional[dict]:
    settings = get_settings()
    if not settings.coc_api_key:
        logger.warning("COC_API_KEY not set — skipping CoC API call")
        return None

    url = f"{COC_BASE_URL}/{path}"
    headers = {"Authorization": f"Bearer {settings.coc_api_key}"}

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, headers=headers)

            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", RETRY_DELAY_SECONDS * attempt))
                logger.warning("CoC API rate limited — retry after %ds (attempt %d)", retry_after, attempt)
                if attempt < MAX_RETRIES:
                    await asyncio.sleep(retry_after)
                    continue
                return None

            if response.status_code == 404:
                logger.info("CoC API 404: %s", path)
                return None

            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            logger.error("CoC API HTTP %s for %s (attempt %d)", e.response.status_code, path, attempt)
            if attempt >= MAX_RETRIES:
                return None
            await asyncio.sleep(RETRY_DELAY_SECONDS * attempt)

        except httpx.RequestError as e:
            logger.error("CoC API request error: %s (attempt %d)", e, attempt)
            if attempt >= MAX_RETRIES:
                return None
            await asyncio.sleep(RETRY_DELAY_SECONDS * attempt)

    return None


# ── Player ────────────────────────────────────────────────────────────────────

def _parse_player_response(data: dict) -> PlayerProfile:
    troops = [
        TroopInfo(name=t["name"], level=t["level"], max_level=t["maxLevel"])
        for t in data.get("troops", [])
    ]
    heroes = [
        HeroInfo(
            name=h["name"],
            level=h["level"],
            max_level=h["maxLevel"],
            is_sleeping=h.get("equipment", []) == [],
        )
        for h in data.get("heroes", [])
    ]
    spells = [
        SpellInfo(name=s["name"], level=s["level"], max_level=s["maxLevel"])
        for s in data.get("spells", [])
    ]
    return PlayerProfile(
        tag=data.get("tag", ""),
        name=data.get("name", ""),
        town_hall_level=data.get("townHallLevel", 1),
        exp_level=data.get("expLevel", 1),
        trophies=data.get("trophies", 0),
        war_stars=data.get("warStars", 0),
        clan_name=data.get("clan", {}).get("name"),
        clan_tag=data.get("clan", {}).get("tag"),
        troops=troops,
        heroes=heroes,
        spells=spells,
        builder_count=data.get("builderHallLevel", 2),
        fetched_at=datetime.utcnow().isoformat(),
    )


async def fetch_player_profile(player_tag: str) -> Optional[PlayerProfile]:
    if not player_tag.startswith("#"):
        player_tag = f"#{player_tag}"

    cache_key = f"player:{player_tag}"
    if _is_cache_fresh(cache_key):
        return _cache[cache_key]["data"]

    encoded = _encode_tag(player_tag)
    data = await _get(f"players/%23{encoded}")
    if not data:
        return None

    profile = _parse_player_response(data)
    _cache_set(cache_key, profile)
    return profile


# ── Clan ──────────────────────────────────────────────────────────────────────

async def fetch_clan(clan_tag: str) -> Optional[dict]:
    if not clan_tag.startswith("#"):
        clan_tag = f"#{clan_tag}"

    cache_key = f"clan:{clan_tag}"
    if _is_cache_fresh(cache_key):
        return _cache[cache_key]["data"]

    encoded = _encode_tag(clan_tag)
    data = await _get(f"clans/%23{encoded}")
    if data:
        _cache_set(cache_key, data)
    return data


async def fetch_clan_war(clan_tag: str) -> Optional[dict]:
    if not clan_tag.startswith("#"):
        clan_tag = f"#{clan_tag}"

    cache_key = f"clan_war:{clan_tag}"
    # Shorter cache for war state
    if cache_key in _cache:
        cached_at = _cache[cache_key].get("_cached_at", 0)
        if (datetime.utcnow().timestamp() - cached_at) < 60:  # 1 min cache
            return _cache[cache_key]["data"]

    encoded = _encode_tag(clan_tag)
    data = await _get(f"clans/%23{encoded}/currentwar")
    if data:
        _cache_set(cache_key, data)
    return data


async def fetch_clan_members(clan_tag: str) -> list[dict]:
    clan = await fetch_clan(clan_tag)
    if not clan:
        return []
    return clan.get("memberList", [])


# ── Leaderboard ───────────────────────────────────────────────────────────────

async def fetch_top_players(limit: int = 10) -> list[dict]:
    cache_key = f"leaderboard:players:{limit}"
    if _is_cache_fresh(cache_key):
        return _cache[cache_key]["data"]

    data = await _get("locations/global/rankings/players")
    if not data:
        return []
    items = data.get("items", [])[:limit]
    _cache_set(cache_key, items)
    return items


def clear_cache(prefix: Optional[str] = None) -> int:
    if prefix is None:
        count = len(_cache)
        _cache.clear()
        return count
    keys = [k for k in list(_cache.keys()) if k.startswith(prefix)]
    for k in keys:
        del _cache[k]
    return len(keys)
