from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime


class Base(DeclarativeBase):
    pass


class Player(Base):
    __tablename__ = "players"

    tag = Column(String(20), primary_key=True)
    name = Column(String(100), nullable=False)
    town_hall_level = Column(Integer, nullable=False)
    exp_level = Column(Integer, default=1)
    trophies = Column(Integer, default=0)
    clan_name = Column(String(100))
    clan_tag = Column(String(20))
    profile_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    sessions = relationship("Session", back_populates="player")
    battles = relationship("BattleResult", back_populates="player")
    memory = relationship("PlayerMemory", back_populates="player", uselist=False)


class Session(Base):
    __tablename__ = "sessions"

    id = Column(String(36), primary_key=True)
    player_tag = Column(String(20), ForeignKey("players.tag"), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    is_replay = Column(Boolean, default=False)
    metadata_json = Column(Text)

    player = relationship("Player", back_populates="sessions")
    events = relationship("GameEventRecord", back_populates="session")
    agent_runs = relationship("AgentRun", back_populates="session")


class GameEventRecord(Base):
    __tablename__ = "game_events"

    id = Column(String(36), primary_key=True)
    session_id = Column(String(36), ForeignKey("sessions.id"), nullable=False)
    event_type = Column(String(50), nullable=False)
    screen_type = Column(String(30))
    frame_id = Column(String(36))
    payload_json = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

    session = relationship("Session", back_populates="events")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(String(36), primary_key=True)
    workflow_id = Column(String(36), nullable=False)
    session_id = Column(String(36), ForeignKey("sessions.id"), nullable=False)
    player_tag = Column(String(20), ForeignKey("players.tag"), nullable=False)
    status = Column(String(20), nullable=False)
    agent = Column(String(50), nullable=False)
    title = Column(String(200))
    summary = Column(Text)
    failure_reason = Column(Text)
    confidence = Column(Float, default=0.0)
    revision_count = Column(Integer, default=0)
    payload_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class BattleResult(Base):
    __tablename__ = "battle_results"

    id = Column(String(36), primary_key=True)
    session_id = Column(String(36), ForeignKey("sessions.id"), nullable=False)
    player_tag = Column(String(20), ForeignKey("players.tag"), nullable=False)
    enemy_tag = Column(String(20))
    stars_earned = Column(Integer, default=0)
    destruction_percent = Column(Float, default=0.0)
    army_used_json = Column(Text)
    was_war_attack = Column(Boolean, default=False)
    is_replay = Column(Boolean, default=False)
    payload_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    player = relationship("Player", back_populates="battles")


class PlayerMemory(Base):
    __tablename__ = "player_memory"

    player_tag = Column(String(20), ForeignKey("players.tag"), primary_key=True)
    playstyle = Column(String(50))
    preferred_army_json = Column(Text)
    battle_outcomes_json = Column(Text)
    upgrade_history_json = Column(Text)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    player = relationship("Player", back_populates="memory")


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(String(36), primary_key=True)
    session_id = Column(String(36), ForeignKey("sessions.id"), nullable=False)
    workflow_id = Column(String(36), nullable=False)
    agent_name = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False)
    input_json = Column(Text)
    output_json = Column(Text)
    duration_ms = Column(Integer)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    session = relationship("Session", back_populates="agent_runs")


class UpgradeRecord(Base):
    __tablename__ = "upgrades"

    id = Column(String(36), primary_key=True)
    player_tag = Column(String(20), ForeignKey("players.tag"), nullable=False)
    item_name = Column(String(100), nullable=False)
    item_type = Column(String(30))
    from_level = Column(Integer)
    to_level = Column(Integer)
    gold_cost = Column(Integer, default=0)
    elixir_cost = Column(Integer, default=0)
    dark_elixir_cost = Column(Integer, default=0)
    builder_time_hours = Column(Float, default=0.0)
    recommended_at = Column(DateTime, default=datetime.utcnow)
    is_completed = Column(Boolean, default=False)
