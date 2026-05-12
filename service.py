from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """yrl2vS9o2xwBGRArRjjUcMqR-_EpE9wbX1ypAcQiibk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """yrl2vS9o2xwBGRArRjjUcMqR-_EpE9wbX1ypAcQiibk=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_timer_events(
    request: Request,
    db: Session,
):

    query = db.query(models.TimerEvents)

    timer_events_all = query.all()
    timer_events_all = (
        [new_data.to_dict() for new_data in timer_events_all]
        if timer_events_all
        else timer_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timer_events_all": timer_events_all},
    }
    return res


async def get_timer_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimerEvents)
    query = query.filter(and_(models.TimerEvents.id == id))

    timer_events_one = query.first()

    timer_events_one = (
        (
            timer_events_one.to_dict()
            if hasattr(timer_events_one, "to_dict")
            else vars(timer_events_one)
        )
        if timer_events_one
        else timer_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timer_events_one": timer_events_one},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_war_room_participants(
    request: Request,
    db: Session,
):

    query = db.query(models.WarRoomParticipants)

    war_room_participants_all = query.all()
    war_room_participants_all = (
        [new_data.to_dict() for new_data in war_room_participants_all]
        if war_room_participants_all
        else war_room_participants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"war_room_participants_all": war_room_participants_all},
    }
    return res


async def get_war_room_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WarRoomParticipants)
    query = query.filter(and_(models.WarRoomParticipants.id == id))

    war_room_participants_one = query.first()

    war_room_participants_one = (
        (
            war_room_participants_one.to_dict()
            if hasattr(war_room_participants_one, "to_dict")
            else vars(war_room_participants_one)
        )
        if war_room_participants_one
        else war_room_participants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"war_room_participants_one": war_room_participants_one},
    }
    return res


async def post_war_room_participants(
    request: Request,
    db: Session,
    raw_data: schemas.PostWarRoomParticipants,
):
    war_room_id: Union[int, float] = raw_data.war_room_id
    participant_identifier: str = raw_data.participant_identifier
    display_name: str = raw_data.display_name
    is_host: Union[int, float] = raw_data.is_host
    is_active: Union[int, float] = raw_data.is_active
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    left_at_dt: str = convert_to_datetime(raw_data.left_at_dt)

    record_to_be_added = {
        "is_host": is_host,
        "is_active": is_active,
        "left_at_dt": left_at_dt,
        "war_room_id": war_room_id,
        "display_name": display_name,
        "joined_at_dt": joined_at_dt,
        "participant_identifier": participant_identifier,
    }
    new_war_room_participants = models.WarRoomParticipants(**record_to_be_added)
    db.add(new_war_room_participants)
    db.commit()
    db.refresh(new_war_room_participants)
    war_room_participants_inserted_record = new_war_room_participants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "war_room_participants_inserted_record": war_room_participants_inserted_record
        },
    }
    return res


async def get_votes(
    request: Request,
    db: Session,
):

    query = db.query(models.Votes)

    votes_all = query.all()
    votes_all = (
        [new_data.to_dict() for new_data in votes_all] if votes_all else votes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_all": votes_all},
    }
    return res


async def get_votes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Votes)
    query = query.filter(and_(models.Votes.id == id))

    votes_one = query.first()

    votes_one = (
        (votes_one.to_dict() if hasattr(votes_one, "to_dict") else vars(votes_one))
        if votes_one
        else votes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_one": votes_one},
    }
    return res


async def post_votes(
    request: Request,
    db: Session,
    raw_data: schemas.PostVotes,
):
    war_room_id: Union[int, float] = raw_data.war_room_id
    participant_identifier: str = raw_data.participant_identifier
    option_index: Union[int, float] = raw_data.option_index
    round: Union[int, float] = raw_data.round
    cast_at_dt: str = convert_to_datetime(raw_data.cast_at_dt)

    record_to_be_added = {
        "round": round,
        "cast_at_dt": cast_at_dt,
        "war_room_id": war_room_id,
        "option_index": option_index,
        "participant_identifier": participant_identifier,
    }
    new_votes = models.Votes(**record_to_be_added)
    db.add(new_votes)
    db.commit()
    db.refresh(new_votes)
    votes_inserted_record = new_votes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_inserted_record": votes_inserted_record},
    }
    return res


async def get_war_rooms(
    request: Request,
    db: Session,
):

    query = db.query(models.WarRooms)

    war_rooms_all = query.all()
    war_rooms_all = (
        [new_data.to_dict() for new_data in war_rooms_all]
        if war_rooms_all
        else war_rooms_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"war_rooms_all": war_rooms_all},
    }
    return res


async def get_war_rooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WarRooms)
    query = query.filter(and_(models.WarRooms.id == id))

    war_rooms_one = query.first()

    war_rooms_one = (
        (
            war_rooms_one.to_dict()
            if hasattr(war_rooms_one, "to_dict")
            else vars(war_rooms_one)
        )
        if war_rooms_one
        else war_rooms_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"war_rooms_one": war_rooms_one},
    }
    return res


async def post_war_rooms(
    request: Request,
    db: Session,
    raw_data: schemas.PostWarRooms,
):
    host_user_id: Union[int, float] = raw_data.host_user_id
    title: str = raw_data.title
    agenda: str = raw_data.agenda
    join_code: str = raw_data.join_code
    status: str = raw_data.status
    voting_options: str = raw_data.voting_options
    timer_duration_seconds: Union[int, float] = raw_data.timer_duration_seconds
    current_voting_round: Union[int, float] = raw_data.current_voting_round
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    record_to_be_added = {
        "title": title,
        "agenda": agenda,
        "status": status,
        "join_code": join_code,
        "ended_at_dt": ended_at_dt,
        "host_user_id": host_user_id,
        "created_at_dt": created_at_dt,
        "voting_options": voting_options,
        "current_voting_round": current_voting_round,
        "timer_duration_seconds": timer_duration_seconds,
    }
    new_war_rooms = models.WarRooms(**record_to_be_added)
    db.add(new_war_rooms)
    db.commit()
    db.refresh(new_war_rooms)
    war_rooms_inserted_record = new_war_rooms.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"war_rooms_inserted_record": war_rooms_inserted_record},
    }
    return res


async def put_war_rooms_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWarRoomsId,
):
    id: str = raw_data.id
    host_user_id: Union[int, float] = raw_data.host_user_id
    title: str = raw_data.title
    agenda: str = raw_data.agenda
    join_code: str = raw_data.join_code
    status: str = raw_data.status
    voting_options: str = raw_data.voting_options
    timer_duration_seconds: Union[int, float] = raw_data.timer_duration_seconds
    current_voting_round: Union[int, float] = raw_data.current_voting_round
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    query = db.query(models.WarRooms)
    query = query.filter(and_(models.WarRooms.id == id))
    war_rooms_edited_record = query.first()

    if war_rooms_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "agenda": agenda,
            "status": status,
            "join_code": join_code,
            "ended_at_dt": ended_at_dt,
            "host_user_id": host_user_id,
            "created_at_dt": created_at_dt,
            "voting_options": voting_options,
            "current_voting_round": current_voting_round,
            "timer_duration_seconds": timer_duration_seconds,
        }.items():
            setattr(war_rooms_edited_record, key, value)

        db.commit()

        db.refresh(war_rooms_edited_record)

        war_rooms_edited_record = (
            war_rooms_edited_record.to_dict()
            if hasattr(war_rooms_edited_record, "to_dict")
            else vars(war_rooms_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"war_rooms_edited_record": war_rooms_edited_record},
    }
    return res


async def delete_war_rooms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WarRooms)
    query = query.filter(and_(models.WarRooms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        war_rooms_deleted = record_to_delete.to_dict()
    else:
        war_rooms_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"war_rooms_deleted": war_rooms_deleted},
    }
    return res


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    war_room_id: Union[int, float] = raw_data.war_room_id
    sender_name: str = raw_data.sender_name
    participant_identifier: str = raw_data.participant_identifier
    is_system_message: Union[int, float] = raw_data.is_system_message
    message: str = raw_data.message
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "message": message,
        "sent_at_dt": sent_at_dt,
        "sender_name": sender_name,
        "war_room_id": war_room_id,
        "is_system_message": is_system_message,
        "participant_identifier": participant_identifier,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    war_room_id: Union[int, float] = raw_data.war_room_id
    sender_name: str = raw_data.sender_name
    participant_identifier: str = raw_data.participant_identifier
    is_system_message: Union[int, float] = raw_data.is_system_message
    message: str = raw_data.message
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "message": message,
            "sent_at_dt": sent_at_dt,
            "sender_name": sender_name,
            "war_room_id": war_room_id,
            "is_system_message": is_system_message,
            "participant_identifier": participant_identifier,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_votes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVotesId,
):
    id: str = raw_data.id
    war_room_id: Union[int, float] = raw_data.war_room_id
    participant_identifier: str = raw_data.participant_identifier
    option_index: Union[int, float] = raw_data.option_index
    round: Union[int, float] = raw_data.round
    cast_at_dt: str = convert_to_datetime(raw_data.cast_at_dt)

    query = db.query(models.Votes)
    query = query.filter(and_(models.Votes.id == id))
    votes_edited_record = query.first()

    if votes_edited_record:
        for key, value in {
            "id": id,
            "round": round,
            "cast_at_dt": cast_at_dt,
            "war_room_id": war_room_id,
            "option_index": option_index,
            "participant_identifier": participant_identifier,
        }.items():
            setattr(votes_edited_record, key, value)

        db.commit()

        db.refresh(votes_edited_record)

        votes_edited_record = (
            votes_edited_record.to_dict()
            if hasattr(votes_edited_record, "to_dict")
            else vars(votes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_edited_record": votes_edited_record},
    }
    return res


async def delete_votes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Votes)
    query = query.filter(and_(models.Votes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        votes_deleted = record_to_delete.to_dict()
    else:
        votes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_deleted": votes_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """yrl2vS9o2xwBGRArRjjUcMqR-_EpE9wbX1ypAcQiibk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_war_room_participants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWarRoomParticipantsId,
):
    id: str = raw_data.id
    war_room_id: Union[int, float] = raw_data.war_room_id
    participant_identifier: str = raw_data.participant_identifier
    display_name: str = raw_data.display_name
    is_host: Union[int, float] = raw_data.is_host
    is_active: Union[int, float] = raw_data.is_active
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    left_at_dt: str = convert_to_datetime(raw_data.left_at_dt)

    query = db.query(models.WarRoomParticipants)
    query = query.filter(and_(models.WarRoomParticipants.id == id))
    war_room_participants_edited_record = query.first()

    if war_room_participants_edited_record:
        for key, value in {
            "id": id,
            "is_host": is_host,
            "is_active": is_active,
            "left_at_dt": left_at_dt,
            "war_room_id": war_room_id,
            "display_name": display_name,
            "joined_at_dt": joined_at_dt,
            "participant_identifier": participant_identifier,
        }.items():
            setattr(war_room_participants_edited_record, key, value)

        db.commit()

        db.refresh(war_room_participants_edited_record)

        war_room_participants_edited_record = (
            war_room_participants_edited_record.to_dict()
            if hasattr(war_room_participants_edited_record, "to_dict")
            else vars(war_room_participants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "war_room_participants_edited_record": war_room_participants_edited_record
        },
    }
    return res


async def delete_war_room_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WarRoomParticipants)
    query = query.filter(and_(models.WarRoomParticipants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        war_room_participants_deleted = record_to_delete.to_dict()
    else:
        war_room_participants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"war_room_participants_deleted": war_room_participants_deleted},
    }
    return res


async def get_session_summaries(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionSummaries)

    session_summaries_all = query.all()
    session_summaries_all = (
        [new_data.to_dict() for new_data in session_summaries_all]
        if session_summaries_all
        else session_summaries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_summaries_all": session_summaries_all},
    }
    return res


async def get_session_summaries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionSummaries)
    query = query.filter(and_(models.SessionSummaries.id == id))

    session_summaries_one = query.first()

    session_summaries_one = (
        (
            session_summaries_one.to_dict()
            if hasattr(session_summaries_one, "to_dict")
            else vars(session_summaries_one)
        )
        if session_summaries_one
        else session_summaries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_summaries_one": session_summaries_one},
    }
    return res


async def post_session_summaries(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionSummaries,
):
    war_room_id: Union[int, float] = raw_data.war_room_id
    host_display_name: str = raw_data.host_display_name
    participant_count: Union[int, float] = raw_data.participant_count
    final_vote_tallies: str = raw_data.final_vote_tallies
    chat_transcript: str = raw_data.chat_transcript
    timer_config_seconds: Union[int, float] = raw_data.timer_config_seconds
    share_token: str = raw_data.share_token
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "share_token": share_token,
        "war_room_id": war_room_id,
        "created_at_dt": created_at_dt,
        "session_end_dt": session_end_dt,
        "chat_transcript": chat_transcript,
        "session_start_dt": session_start_dt,
        "host_display_name": host_display_name,
        "participant_count": participant_count,
        "final_vote_tallies": final_vote_tallies,
        "timer_config_seconds": timer_config_seconds,
    }
    new_session_summaries = models.SessionSummaries(**record_to_be_added)
    db.add(new_session_summaries)
    db.commit()
    db.refresh(new_session_summaries)
    session_summaries_inserted_record = new_session_summaries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "session_summaries_inserted_record": session_summaries_inserted_record
        },
    }
    return res


async def put_session_summaries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionSummariesId,
):
    id: str = raw_data.id
    war_room_id: Union[int, float] = raw_data.war_room_id
    host_display_name: str = raw_data.host_display_name
    participant_count: Union[int, float] = raw_data.participant_count
    final_vote_tallies: str = raw_data.final_vote_tallies
    chat_transcript: str = raw_data.chat_transcript
    timer_config_seconds: Union[int, float] = raw_data.timer_config_seconds
    share_token: str = raw_data.share_token
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SessionSummaries)
    query = query.filter(and_(models.SessionSummaries.id == id))
    session_summaries_edited_record = query.first()

    if session_summaries_edited_record:
        for key, value in {
            "id": id,
            "share_token": share_token,
            "war_room_id": war_room_id,
            "created_at_dt": created_at_dt,
            "session_end_dt": session_end_dt,
            "chat_transcript": chat_transcript,
            "session_start_dt": session_start_dt,
            "host_display_name": host_display_name,
            "participant_count": participant_count,
            "final_vote_tallies": final_vote_tallies,
            "timer_config_seconds": timer_config_seconds,
        }.items():
            setattr(session_summaries_edited_record, key, value)

        db.commit()

        db.refresh(session_summaries_edited_record)

        session_summaries_edited_record = (
            session_summaries_edited_record.to_dict()
            if hasattr(session_summaries_edited_record, "to_dict")
            else vars(session_summaries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_summaries_edited_record": session_summaries_edited_record},
    }
    return res


async def delete_session_summaries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionSummaries)
    query = query.filter(and_(models.SessionSummaries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_summaries_deleted = record_to_delete.to_dict()
    else:
        session_summaries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_summaries_deleted": session_summaries_deleted},
    }
    return res


async def post_timer_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostTimerEvents,
):
    war_room_id: Union[int, float] = raw_data.war_room_id
    event_type: str = raw_data.event_type
    remaining_seconds: Union[int, float] = raw_data.remaining_seconds
    triggered_by: str = raw_data.triggered_by
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    record_to_be_added = {
        "event_type": event_type,
        "war_room_id": war_room_id,
        "triggered_by": triggered_by,
        "occurred_at_dt": occurred_at_dt,
        "remaining_seconds": remaining_seconds,
    }
    new_timer_events = models.TimerEvents(**record_to_be_added)
    db.add(new_timer_events)
    db.commit()
    db.refresh(new_timer_events)
    timer_events_inserted_record = new_timer_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timer_events_inserted_record": timer_events_inserted_record},
    }
    return res


async def put_timer_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTimerEventsId,
):
    id: str = raw_data.id
    war_room_id: Union[int, float] = raw_data.war_room_id
    event_type: str = raw_data.event_type
    remaining_seconds: Union[int, float] = raw_data.remaining_seconds
    triggered_by: str = raw_data.triggered_by
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    query = db.query(models.TimerEvents)
    query = query.filter(and_(models.TimerEvents.id == id))
    timer_events_edited_record = query.first()

    if timer_events_edited_record:
        for key, value in {
            "id": id,
            "event_type": event_type,
            "war_room_id": war_room_id,
            "triggered_by": triggered_by,
            "occurred_at_dt": occurred_at_dt,
            "remaining_seconds": remaining_seconds,
        }.items():
            setattr(timer_events_edited_record, key, value)

        db.commit()

        db.refresh(timer_events_edited_record)

        timer_events_edited_record = (
            timer_events_edited_record.to_dict()
            if hasattr(timer_events_edited_record, "to_dict")
            else vars(timer_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timer_events_edited_record": timer_events_edited_record},
    }
    return res


async def delete_timer_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimerEvents)
    query = query.filter(and_(models.TimerEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        timer_events_deleted = record_to_delete.to_dict()
    else:
        timer_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timer_events_deleted": timer_events_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJha3NoYXlAbm92b3N0YWNrLmNvbSIsICJ1c2VyX2lkIjogImU3NDgxMGE2ZjY1NzQ5NWZiMTY4MDg3YzdkYjU2YjIzIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkFrc2hheSBTcml2YXN0YXZhIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc5MTkwNTAxLCAiZXhwaXJ5X3RpbWUiOiAxNzc5MTkwNTAxfQh4y9DiiWe5mLPouaYgIYxqKzvcAa8CBr51vifgWaV4p5_NbkkqcfsmZNCTmRHb1EaJDbWoZGJtdEUj4sKTxgk",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_b492e00ca11d44f3967296f3f5bb4898",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res
