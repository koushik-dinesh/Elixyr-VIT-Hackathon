"""
WebSocket handler for real-time frame/event pipeline.
Each session_id maps to one authenticated WebSocket connection.
Player isolation: messages are only delivered to the owning session.
"""
from __future__ import annotations

import json
import asyncio
import logging
from datetime import datetime
from typing import Dict, Optional

from fastapi import WebSocket, WebSocketDisconnect

from ..services.session_manager import get_session as get_mem_session, create_session_token
from ..schemas.events import GameEventType

logger = logging.getLogger(__name__)

HEARTBEAT_INTERVAL = 30  # seconds
HEARTBEAT_TIMEOUT = 10   # seconds to wait for pong before closing

# session_id → WebSocket
active_connections: Dict[str, WebSocket] = {}
# session_id → player_tag
session_players: Dict[str, str] = {}


async def websocket_handler(websocket: WebSocket, session_id: str):
    await websocket.accept()

    # Auth: first message must be {type: "auth", token: "<session_token>"}
    # or the session must already exist in memory (auto-auth for demo/replay)
    player_tag: Optional[str] = None

    try:
        raw_auth = await asyncio.wait_for(websocket.receive_text(), timeout=10.0)
        auth_msg = json.loads(raw_auth)
    except (asyncio.TimeoutError, json.JSONDecodeError):
        await websocket.send_json({"type": "error", "detail": "Auth timeout or invalid JSON"})
        await websocket.close(code=4001)
        return

    if auth_msg.get("type") == "auth":
        token = auth_msg.get("token", "")
        mem_session = get_mem_session(session_id)
        if mem_session:
            player_tag = mem_session.player_tag
        elif token:
            from ..services.session_manager import get_session_by_token
            tok_session = get_session_by_token(token)
            if tok_session:
                player_tag = tok_session.player_tag
            else:
                await websocket.send_json({"type": "error", "detail": "Invalid session token"})
                await websocket.close(code=4003)
                return
        else:
            # Allow unauthenticated replay sessions for demo
            if auth_msg.get("replay"):
                player_tag = auth_msg.get("player_tag", "DEMO")
                create_session_token(player_tag, session_id, is_replay=True)
            else:
                await websocket.send_json({"type": "error", "detail": "Auth required"})
                await websocket.close(code=4003)
                return
    else:
        await websocket.send_json({"type": "error", "detail": "First message must be auth"})
        await websocket.close(code=4001)
        return

    active_connections[session_id] = websocket
    session_players[session_id] = player_tag
    logger.info("WebSocket authenticated: session=%s player=%s", session_id, player_tag)

    await websocket.send_json({
        "type": "connected",
        "session_id": session_id,
        "player_tag": player_tag,
        "timestamp": datetime.utcnow().isoformat(),
    })

    heartbeat_task = asyncio.create_task(_heartbeat_loop(websocket, session_id))

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                message = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "detail": "Invalid JSON"})
                continue

            await _handle_message(websocket, session_id, player_tag, message)

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected: session=%s", session_id)
    except Exception as e:
        logger.error("WebSocket error session=%s: %s", session_id, e)
    finally:
        heartbeat_task.cancel()
        active_connections.pop(session_id, None)
        session_players.pop(session_id, None)


async def _handle_message(
    websocket: WebSocket,
    session_id: str,
    player_tag: str,
    message: dict,
) -> None:
    msg_type = message.get("type", "")
    logger.debug("WS message type=%s session=%s", msg_type, session_id)

    if msg_type == "frame":
        # Frame received — Phase 4 will wire actual processing
        frame_id = message.get("frame_id", "")
        screen_type = message.get("screen_type", "UNKNOWN")
        await websocket.send_json({
            "type": "frame_acknowledged",
            "session_id": session_id,
            "frame_id": frame_id,
            "screen_type": screen_type,
            "timestamp": datetime.utcnow().isoformat(),
            "note": "Frame processing wired in Phase 4",
        })

    elif msg_type == "event":
        # Inline event (alternative to REST /events)
        event_data = message.get("event", {})
        event_type = event_data.get("event_type", "")
        logger.info("WS inline event: type=%s session=%s", event_type, session_id)
        await websocket.send_json({
            "type": "event_acknowledged",
            "session_id": session_id,
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
        })

    elif msg_type == "ping":
        await websocket.send_json({
            "type": "pong",
            "session_id": session_id,
            "timestamp": datetime.utcnow().isoformat(),
        })

    elif msg_type == "pong":
        # Heartbeat pong — handled by heartbeat loop via flag; ignore here
        pass

    elif msg_type == "request_annotations":
        frame_id = message.get("frame_id")
        await websocket.send_json({
            "type": "annotation_set",
            "annotation_set": None,
            "frame_id": frame_id,
            "session_id": session_id,
            "note": "Agent annotation output wired in Phase 5/7",
            "timestamp": datetime.utcnow().isoformat(),
        })

    elif msg_type == "subscribe_session":
        await websocket.send_json({
            "type": "subscribed",
            "session_id": session_id,
            "timestamp": datetime.utcnow().isoformat(),
        })

    else:
        await websocket.send_json({
            "type": "unknown_message_type",
            "received_type": msg_type,
            "session_id": session_id,
        })


async def _heartbeat_loop(websocket: WebSocket, session_id: str) -> None:
    while True:
        await asyncio.sleep(HEARTBEAT_INTERVAL)
        try:
            await websocket.send_json({
                "type": "ping",
                "session_id": session_id,
                "timestamp": datetime.utcnow().isoformat(),
            })
        except Exception:
            break


async def broadcast_to_session(session_id: str, payload: dict) -> bool:
    ws = active_connections.get(session_id)
    if not ws:
        return False
    try:
        await ws.send_json(payload)
        return True
    except Exception as e:
        logger.error("WebSocket broadcast error session=%s: %s", session_id, e)
        active_connections.pop(session_id, None)
        session_players.pop(session_id, None)
        return False


async def broadcast_to_player(player_tag: str, payload: dict) -> int:
    """Broadcast to all active sessions for a player. Returns count sent."""
    sent = 0
    for sid, pt in list(session_players.items()):
        if pt == player_tag:
            if await broadcast_to_session(sid, payload):
                sent += 1
    return sent


async def broadcast_annotation_invalidated(session_id: str, reason: str, previous_frame_id: Optional[str] = None) -> bool:
    return await broadcast_to_session(session_id, {
        "type": "annotations_invalidated",
        "session_id": session_id,
        "reason": reason,
        "previous_frame_id": previous_frame_id,
        "timestamp": datetime.utcnow().isoformat(),
    })
