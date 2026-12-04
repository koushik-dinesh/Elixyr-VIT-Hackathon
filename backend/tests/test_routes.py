"""
REST API endpoint tests (non-CoC-API tests that don't need external keys).
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

from ..main import app
from ..schemas.player import PlayerProfile, TroopInfo, HeroInfo


client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


def test_knowledge_buildings():
    response = client.get("/api/knowledge/buildings?th_level=10")
    assert response.status_code == 200
    data = response.json()
    assert data["th_level"] == 10
    assert isinstance(data["buildings"], list)
    assert len(data["buildings"]) > 0


def test_knowledge_troops():
    response = client.get("/api/knowledge/troops?th_level=10")
    assert response.status_code == 200
    data = response.json()
    assert "troops" in data
    assert "heroes" in data
    assert "spells" in data
    assert any(t["name"] == "Dragon" for t in data["troops"])


def test_knowledge_buildings_invalid_th():
    response = client.get("/api/knowledge/buildings?th_level=99")
    assert response.status_code == 422  # Pydantic validation failure


def test_connect_player_no_key():
    # Without a CoC API key, should return 503
    response = client.post("/api/players/connect", json={"player_tag": "#TEST1234"})
    assert response.status_code == 503


def test_connect_player_normalizes_tag():
    # Even without key it should try with the # prefix
    with patch("backend.api.routes.fetch_player_profile", new_callable=AsyncMock) as mock_fetch:
        mock_fetch.return_value = None
        response = client.post("/api/players/connect", json={"player_tag": "TEST1234"})
        called_tag = mock_fetch.call_args[0][0]
        assert called_tag.startswith("#")


def test_recommendations_no_session():
    response = client.get("/api/recommendations")
    assert response.status_code == 200
    data = response.json()
    assert data["recommendations"] == []
    assert "note" in data


def test_battles_missing_param():
    response = client.get("/api/battles")  # missing required player_tag
    assert response.status_code == 422


def test_upgrades_missing_param():
    response = client.get("/api/upgrades")  # missing required player_tag
    assert response.status_code == 422


def test_agent_runs_missing_param():
    response = client.get("/api/agent-runs")  # missing required session_id
    assert response.status_code == 422


def test_sessions_no_tag():
    response = client.get("/api/sessions")
    assert response.status_code == 200
    data = response.json()
    assert "note" in data


def test_annotations_latest():
    response = client.get("/api/annotations/latest")
    assert response.status_code == 200
    data = response.json()
    assert "annotation_set" in data
