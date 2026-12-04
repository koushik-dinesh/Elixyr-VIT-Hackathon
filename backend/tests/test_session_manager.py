"""
Session manager tests.
"""
import pytest
from ..services.session_manager import (
    create_session_token, get_session, get_session_by_token,
    invalidate_session, get_sessions_for_player, purge_expired_sessions,
)


def test_create_and_get_session():
    s = create_session_token("#PLAYER1")
    assert s.session_id is not None
    assert s.token is not None
    assert s.player_tag == "#PLAYER1"

    fetched = get_session(s.session_id)
    assert fetched is not None
    assert fetched.player_tag == "#PLAYER1"


def test_get_session_by_token():
    s = create_session_token("#PLAYER2")
    fetched = get_session_by_token(s.token)
    assert fetched is not None
    assert fetched.session_id == s.session_id


def test_invalidate_session():
    s = create_session_token("#PLAYER3")
    invalidate_session(s.session_id)
    assert get_session(s.session_id) is None
    assert get_session_by_token(s.token) is None


def test_get_sessions_for_player():
    p = "#PLAYER_MULTI"
    s1 = create_session_token(p)
    s2 = create_session_token(p)
    sessions = get_sessions_for_player(p)
    ids = [s.session_id for s in sessions]
    assert s1.session_id in ids
    assert s2.session_id in ids


def test_replay_session():
    s = create_session_token("#REPLAY_PLAYER", is_replay=True)
    fetched = get_session(s.session_id)
    assert fetched.is_replay


def test_purge_expired_sessions():
    # Manually set created_at to past
    from datetime import datetime, timedelta
    s = create_session_token("#EXPIRE_PLAYER")
    from ..services import session_manager
    session_manager._sessions[s.session_id].created_at = datetime.utcnow() - timedelta(hours=2)
    purge_expired_sessions()
    assert get_session(s.session_id) is None
