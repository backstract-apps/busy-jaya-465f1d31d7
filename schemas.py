from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ChatMessages(BaseModel):
    war_room_id: int
    sender_name: str
    participant_identifier: Optional[str]=None
    is_system_message: int
    message: str
    sent_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    war_room_id: int
    sender_name: str
    participant_identifier: Optional[str]=None
    is_system_message: int
    message: str
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionSummaries(BaseModel):
    war_room_id: int
    host_display_name: str
    participant_count: int
    final_vote_tallies: Optional[str]=None
    chat_transcript: Optional[str]=None
    timer_config_seconds: Optional[Union[int, float]]=None
    share_token: str
    session_start_dt: Optional[Any]=None
    session_end_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSessionSummaries(BaseModel):
    war_room_id: int
    host_display_name: str
    participant_count: int
    final_vote_tallies: Optional[str]=None
    chat_transcript: Optional[str]=None
    timer_config_seconds: Optional[Union[int, float]]=None
    share_token: str
    session_start_dt: Optional[Any]=None
    session_end_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TimerEvents(BaseModel):
    war_room_id: int
    event_type: str
    remaining_seconds: Optional[Union[int, float]]=None
    triggered_by: str
    occurred_at_dt: Optional[Any]=None


class ReadTimerEvents(BaseModel):
    war_room_id: int
    event_type: str
    remaining_seconds: Optional[Union[int, float]]=None
    triggered_by: str
    occurred_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Votes(BaseModel):
    war_room_id: int
    participant_identifier: str
    option_index: int
    round: int
    cast_at_dt: Optional[Any]=None


class ReadVotes(BaseModel):
    war_room_id: int
    participant_identifier: str
    option_index: int
    round: int
    cast_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WarRoomParticipants(BaseModel):
    war_room_id: int
    participant_identifier: str
    display_name: str
    is_host: int
    is_active: int
    joined_at_dt: Optional[Any]=None
    left_at_dt: Optional[Any]=None


class ReadWarRoomParticipants(BaseModel):
    war_room_id: int
    participant_identifier: str
    display_name: str
    is_host: int
    is_active: int
    joined_at_dt: Optional[Any]=None
    left_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WarRooms(BaseModel):
    host_user_id: int
    title: str
    agenda: Optional[str]=None
    join_code: str
    status: str
    voting_options: Optional[str]=None
    timer_duration_seconds: int
    current_voting_round: int
    created_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None


class ReadWarRooms(BaseModel):
    host_user_id: int
    title: str
    agenda: Optional[str]=None
    join_code: str
    status: str
    voting_options: Optional[str]=None
    timer_duration_seconds: int
    current_voting_round: int
    created_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostWarRoomParticipants(BaseModel):
    war_room_id: int = Field(...)
    participant_identifier: str = Field(..., max_length=255)
    display_name: str = Field(..., max_length=100)
    is_host: int = Field(...)
    is_active: int = Field(...)
    joined_at_dt: Optional[str]=None
    left_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVotes(BaseModel):
    war_room_id: int = Field(...)
    participant_identifier: str = Field(..., max_length=255)
    option_index: int = Field(...)
    round: int = Field(...)
    cast_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWarRooms(BaseModel):
    host_user_id: int = Field(...)
    title: str = Field(..., max_length=255)
    agenda: Optional[str]=None
    join_code: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    voting_options: Optional[str]=None
    timer_duration_seconds: int = Field(...)
    current_voting_round: int = Field(...)
    created_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWarRoomsId(BaseModel):
    id: str = Field(..., max_length=100)
    host_user_id: int = Field(...)
    title: str = Field(..., max_length=255)
    agenda: Optional[str]=None
    join_code: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    voting_options: Optional[str]=None
    timer_duration_seconds: int = Field(...)
    current_voting_round: int = Field(...)
    created_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatMessages(BaseModel):
    war_room_id: int = Field(...)
    sender_name: str = Field(..., max_length=100)
    participant_identifier: Optional[str]=None
    is_system_message: int = Field(...)
    message: str = Field(..., max_length=100)
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    war_room_id: int = Field(...)
    sender_name: str = Field(..., max_length=100)
    participant_identifier: Optional[str]=None
    is_system_message: int = Field(...)
    message: str = Field(..., max_length=100)
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVotesId(BaseModel):
    id: str = Field(..., max_length=100)
    war_room_id: Union[int, float] = Field(...)
    participant_identifier: str = Field(..., max_length=255)
    option_index: Union[int, float] = Field(...)
    round: Union[int, float] = Field(...)
    cast_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWarRoomParticipantsId(BaseModel):
    id: str = Field(..., max_length=100)
    war_room_id: Union[int, float] = Field(...)
    participant_identifier: str = Field(..., max_length=255)
    display_name: str = Field(..., max_length=100)
    is_host: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    joined_at_dt: Optional[str]=None
    left_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessionSummaries(BaseModel):
    war_room_id: Union[int, float] = Field(...)
    host_display_name: str = Field(..., max_length=255)
    participant_count: Union[int, float] = Field(...)
    final_vote_tallies: Optional[str]=None
    chat_transcript: Optional[str]=None
    timer_config_seconds: Optional[Union[int, float]]=None
    share_token: str = Field(..., max_length=64)
    session_start_dt: Optional[str]=None
    session_end_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionSummariesId(BaseModel):
    id: str = Field(..., max_length=100)
    war_room_id: Union[int, float] = Field(...)
    host_display_name: str = Field(..., max_length=255)
    participant_count: Union[int, float] = Field(...)
    final_vote_tallies: Optional[str]=None
    chat_transcript: Optional[str]=None
    timer_config_seconds: Optional[Union[int, float]]=None
    share_token: str = Field(..., max_length=64)
    session_start_dt: Optional[str]=None
    session_end_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTimerEvents(BaseModel):
    war_room_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=20)
    remaining_seconds: Optional[Union[int, float]]=None
    triggered_by: str = Field(..., max_length=255)
    occurred_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTimerEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    war_room_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=20)
    remaining_seconds: Optional[Union[int, float]]=None
    triggered_by: str = Field(..., max_length=255)
    occurred_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetTimerEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_timer_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWarRoomParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for get_war_room_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVotesIdQueryParams(BaseModel):
    """Query parameter validation for get_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWarRoomsIdQueryParams(BaseModel):
    """Query parameter validation for get_war_rooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWarRoomsIdQueryParams(BaseModel):
    """Query parameter validation for delete_war_rooms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWarRoomParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_war_room_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionSummariesIdQueryParams(BaseModel):
    """Query parameter validation for get_session_summaries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionSummariesIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_summaries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTimerEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_timer_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
