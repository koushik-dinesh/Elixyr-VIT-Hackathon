"""
Session token management and in-memory session registry.
Session tokens are short-lived opaque strings — not JWTs.
They tie a WebSocket connection to a player_tag and DB session_id.
"""
import secrets
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional
import logging

logger = logging.getLogger(__name__)

TOKEN_LENGTH = 32
TOKEN_TTL_SECONDS = 3600  # 1 hour


@dataclass
class ActiveSession:
    session_id: str
    player_tag: str
    token: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    is_replay: bool = False


_sessions: dict[str, ActiveSession] = {}   # session_id → ActiveSession
_tokens: dict[str, str] = {}               # token → session_id


def create_session_token(player_tag: str, session_id: Optional[str] = None, is_replay: bool = False) -> ActiveSession:
    sid = session_id or str(uuid.uuid4())
    token = secrets.token_hex(TOKEN_LENGTH // 2)
    session = ActiveSession(
        session_id=sid,
        player_tag=player_tag,
        token=token,
        created_at=datetime.utcnow(),
        is_replay=is_replay,
    )
    _sessions[sid] = session
    _tokens[token] = sid
    logger.info("Session token created: session=%s player=%s", sid, player_tag)
    return session


def get_session_by_token(token: str) -> Optional[ActiveSession]:
    sid = _tokens.get(token)
    if not sid:
        return None
    return _sessions.get(sid)


def get_session(session_id: str) -> Optional[ActiveSession]:
    return _sessions.get(session_id)


def invalidate_session(session_id: str) -> None:
    session = _sessions.pop(session_id, None)
    if session:
        _tokens.pop(session.token, None)
        logger.info("Session invalidated: session=%s", session_id)


def get_sessions_for_player(player_tag: str) -> list[ActiveSession]:
    return [s for s in _sessions.values() if s.player_tag == player_tag]


def purge_expired_sessions() -> int:
    cutoff = datetime.utcnow() - timedelta(seconds=TOKEN_TTL_SECONDS)
    expired = [sid for sid, s in _sessions.items() if s.created_at < cutoff]
    for sid in expired:
        invalidate_session(sid)
    if expired:
        logger.info("Purged %d expired sessions", len(expired))
    return len(expired)
