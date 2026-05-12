from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ChatMessages(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    war_room_id = Column(Integer)
    sender_name = Column(String)
    participant_identifier = Column(String, nullable=True)
    is_system_message = Column(Integer)
    message = Column(String)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SessionSummaries(Base):
    __tablename__ = "session_summaries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    war_room_id = Column(Integer)
    host_display_name = Column(String)
    participant_count = Column(Integer)
    final_vote_tallies = Column(String, nullable=True)
    chat_transcript = Column(String, nullable=True)
    timer_config_seconds = Column(Integer, nullable=True)
    share_token = Column(String)
    session_start_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    session_end_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TimerEvents(Base):
    __tablename__ = "timer_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    war_room_id = Column(Integer)
    event_type = Column(String)
    remaining_seconds = Column(Integer, nullable=True)
    triggered_by = Column(String)
    occurred_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Votes(Base):
    __tablename__ = "votes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    war_room_id = Column(Integer)
    participant_identifier = Column(String)
    option_index = Column(Integer)
    round = Column(Integer)
    cast_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WarRoomParticipants(Base):
    __tablename__ = "war_room_participants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    war_room_id = Column(Integer)
    participant_identifier = Column(String)
    display_name = Column(String)
    is_host = Column(Integer)
    is_active = Column(Integer)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    left_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WarRooms(Base):
    __tablename__ = "war_rooms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    host_user_id = Column(Integer)
    title = Column(String)
    agenda = Column(String, nullable=True)
    join_code = Column(String)
    status = Column(String)
    voting_options = Column(String, nullable=True)
    timer_duration_seconds = Column(Integer)
    current_voting_round = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


