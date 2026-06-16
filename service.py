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


async def get_media(
    request: Request,
    db: Session,
):

    query = db.query(models.Media)

    media_all = query.all()
    media_all = (
        [new_data.to_dict() for new_data in media_all] if media_all else media_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_all": media_all},
    }
    return res


async def get_media_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Media)
    query = query.filter(and_(models.Media.id == id))

    media_one = query.first()

    media_one = (
        (media_one.to_dict() if hasattr(media_one, "to_dict") else vars(media_one))
        if media_one
        else media_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_one": media_one},
    }
    return res


async def post_media(
    request: Request,
    db: Session,
    raw_data: schemas.PostMedia,
):
    trip_id: Union[int, float] = raw_data.trip_id
    entry_id: Union[int, float] = raw_data.entry_id
    url: str = raw_data.url
    caption: str = raw_data.caption
    taken_at_dt: str = convert_to_datetime(raw_data.taken_at_dt)
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "url": url,
        "caption": caption,
        "trip_id": trip_id,
        "entry_id": entry_id,
        "latitude": latitude,
        "longitude": longitude,
        "taken_at_dt": taken_at_dt,
        "created_at_dt": created_at_dt,
    }
    new_media = models.Media(**record_to_be_added)
    db.add(new_media)
    db.commit()
    db.refresh(new_media)
    media_inserted_record = new_media.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_inserted_record": media_inserted_record},
    }
    return res


async def put_media_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMediaId,
):
    id: str = raw_data.id
    trip_id: Union[int, float] = raw_data.trip_id
    entry_id: Union[int, float] = raw_data.entry_id
    url: str = raw_data.url
    caption: str = raw_data.caption
    taken_at_dt: str = convert_to_datetime(raw_data.taken_at_dt)
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Media)
    query = query.filter(and_(models.Media.id == id))
    media_edited_record = query.first()

    if media_edited_record:
        for key, value in {
            "id": id,
            "url": url,
            "caption": caption,
            "trip_id": trip_id,
            "entry_id": entry_id,
            "latitude": latitude,
            "longitude": longitude,
            "taken_at_dt": taken_at_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(media_edited_record, key, value)

        db.commit()

        db.refresh(media_edited_record)

        media_edited_record = (
            media_edited_record.to_dict()
            if hasattr(media_edited_record, "to_dict")
            else vars(media_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_edited_record": media_edited_record},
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

    secret_key = """6nC8ZbWpalecOGP8XsYxsDwunA_98qnfIfDv_xpQcRA="""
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJha2Nzc3NhbGVzQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjcwOWYxZWQ0MTE0MTRhODhhYTA0NzA5MTMyOWJkZTgxIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkFha2Fua3NoYVNlcnZpY2VzIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyMjAzNzI5LCAiZXhwaXJ5X3RpbWUiOiAxNzgyMjAzNzI5ff70DuQhNKrRpYqyGwuvDMSjJxqZ9f8UNOy882yFTWcvYQ4t9NxWTsZz_H3OVatJeE6FMOJxkPbzibRrf37V3Ao",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_67794c8269654aa8899ef80a0afa8d90",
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
            """6nC8ZbWpalecOGP8XsYxsDwunA_98qnfIfDv_xpQcRA=""",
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


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    home_country: str = raw_data.home_country
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "home_country": home_country,
        "created_at_dt": created_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    home_country: str = raw_data.home_country
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "home_country": home_country,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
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


async def get_places(
    request: Request,
    db: Session,
):

    query = db.query(models.Places)

    places_all = query.all()
    places_all = (
        [new_data.to_dict() for new_data in places_all] if places_all else places_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"places_all": places_all},
    }
    return res


async def get_places_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Places)
    query = query.filter(and_(models.Places.id == id))

    places_one = query.first()

    places_one = (
        (places_one.to_dict() if hasattr(places_one, "to_dict") else vars(places_one))
        if places_one
        else places_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"places_one": places_one},
    }
    return res


async def post_places(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlaces,
):
    trip_id: Union[int, float] = raw_data.trip_id
    name: str = raw_data.name
    category: str = raw_data.category
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    rating: Union[int, float] = raw_data.rating
    notes: str = raw_data.notes
    visited_on: str = raw_data.visited_on
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "notes": notes,
        "rating": rating,
        "trip_id": trip_id,
        "category": category,
        "latitude": latitude,
        "longitude": longitude,
        "visited_on": visited_on,
        "created_at_dt": created_at_dt,
    }
    new_places = models.Places(**record_to_be_added)
    db.add(new_places)
    db.commit()
    db.refresh(new_places)
    places_inserted_record = new_places.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"places_inserted_record": places_inserted_record},
    }
    return res


async def put_places_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlacesId,
):
    id: str = raw_data.id
    trip_id: Union[int, float] = raw_data.trip_id
    name: str = raw_data.name
    category: str = raw_data.category
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    rating: Union[int, float] = raw_data.rating
    notes: str = raw_data.notes
    visited_on: str = raw_data.visited_on
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Places)
    query = query.filter(and_(models.Places.id == id))
    places_edited_record = query.first()

    if places_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "notes": notes,
            "rating": rating,
            "trip_id": trip_id,
            "category": category,
            "latitude": latitude,
            "longitude": longitude,
            "visited_on": visited_on,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(places_edited_record, key, value)

        db.commit()

        db.refresh(places_edited_record)

        places_edited_record = (
            places_edited_record.to_dict()
            if hasattr(places_edited_record, "to_dict")
            else vars(places_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"places_edited_record": places_edited_record},
    }
    return res


async def delete_places_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Places)
    query = query.filter(and_(models.Places.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        places_deleted = record_to_delete.to_dict()
    else:
        places_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"places_deleted": places_deleted},
    }
    return res


async def get_trip_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.TripStats)

    trip_stats_all = query.all()
    trip_stats_all = (
        [new_data.to_dict() for new_data in trip_stats_all]
        if trip_stats_all
        else trip_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_stats_all": trip_stats_all},
    }
    return res


async def get_trip_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TripStats)
    query = query.filter(and_(models.TripStats.id == id))

    trip_stats_one = query.first()

    trip_stats_one = (
        (
            trip_stats_one.to_dict()
            if hasattr(trip_stats_one, "to_dict")
            else vars(trip_stats_one)
        )
        if trip_stats_one
        else trip_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_stats_one": trip_stats_one},
    }
    return res


async def post_trip_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostTripStats,
):
    user_id: Union[int, float] = raw_data.user_id
    total_trips: Union[int, float] = raw_data.total_trips
    total_countries: Union[int, float] = raw_data.total_countries
    total_cities: Union[int, float] = raw_data.total_cities
    total_travel_days: Union[int, float] = raw_data.total_travel_days
    total_places_visited: Union[int, float] = raw_data.total_places_visited
    most_visited_region: str = raw_data.most_visited_region
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "total_trips": total_trips,
        "total_cities": total_cities,
        "updated_at_dt": updated_at_dt,
        "total_countries": total_countries,
        "total_travel_days": total_travel_days,
        "most_visited_region": most_visited_region,
        "total_places_visited": total_places_visited,
    }
    new_trip_stats = models.TripStats(**record_to_be_added)
    db.add(new_trip_stats)
    db.commit()
    db.refresh(new_trip_stats)
    trip_stats_inserted_record = new_trip_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_stats_inserted_record": trip_stats_inserted_record},
    }
    return res


async def put_trip_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTripStatsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    total_trips: Union[int, float] = raw_data.total_trips
    total_countries: Union[int, float] = raw_data.total_countries
    total_cities: Union[int, float] = raw_data.total_cities
    total_travel_days: Union[int, float] = raw_data.total_travel_days
    total_places_visited: Union[int, float] = raw_data.total_places_visited
    most_visited_region: str = raw_data.most_visited_region
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.TripStats)
    query = query.filter(and_(models.TripStats.id == id))
    trip_stats_edited_record = query.first()

    if trip_stats_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "total_trips": total_trips,
            "total_cities": total_cities,
            "updated_at_dt": updated_at_dt,
            "total_countries": total_countries,
            "total_travel_days": total_travel_days,
            "most_visited_region": most_visited_region,
            "total_places_visited": total_places_visited,
        }.items():
            setattr(trip_stats_edited_record, key, value)

        db.commit()

        db.refresh(trip_stats_edited_record)

        trip_stats_edited_record = (
            trip_stats_edited_record.to_dict()
            if hasattr(trip_stats_edited_record, "to_dict")
            else vars(trip_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_stats_edited_record": trip_stats_edited_record},
    }
    return res


async def delete_trip_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TripStats)
    query = query.filter(and_(models.TripStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trip_stats_deleted = record_to_delete.to_dict()
    else:
        trip_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_stats_deleted": trip_stats_deleted},
    }
    return res


async def get_trips(
    request: Request,
    db: Session,
):

    query = db.query(models.Trips)

    trips_all = query.all()
    trips_all = (
        [new_data.to_dict() for new_data in trips_all] if trips_all else trips_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_all": trips_all},
    }
    return res


async def get_trips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.id == id))

    trips_one = query.first()

    trips_one = (
        (trips_one.to_dict() if hasattr(trips_one, "to_dict") else vars(trips_one))
        if trips_one
        else trips_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_one": trips_one},
    }
    return res


async def post_trips(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrips,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    description: str = raw_data.description
    destination: str = raw_data.destination
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    cover_image_url: str = raw_data.cover_image_url
    travel_type: str = raw_data.travel_type
    status: str = raw_data.status
    is_public: Union[int, float] = raw_data.is_public
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "user_id": user_id,
        "end_date": end_date,
        "is_public": is_public,
        "start_date": start_date,
        "description": description,
        "destination": destination,
        "travel_type": travel_type,
        "created_at_dt": created_at_dt,
        "cover_image_url": cover_image_url,
    }
    new_trips = models.Trips(**record_to_be_added)
    db.add(new_trips)
    db.commit()
    db.refresh(new_trips)
    trips_inserted_record = new_trips.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_inserted_record": trips_inserted_record},
    }
    return res


async def get_log_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.LogEntries)

    log_entries_all = query.all()
    log_entries_all = (
        [new_data.to_dict() for new_data in log_entries_all]
        if log_entries_all
        else log_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"log_entries_all": log_entries_all},
    }
    return res


async def get_log_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LogEntries)
    query = query.filter(and_(models.LogEntries.id == id))

    log_entries_one = query.first()

    log_entries_one = (
        (
            log_entries_one.to_dict()
            if hasattr(log_entries_one, "to_dict")
            else vars(log_entries_one)
        )
        if log_entries_one
        else log_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"log_entries_one": log_entries_one},
    }
    return res


async def put_trips_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTripsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    description: str = raw_data.description
    destination: str = raw_data.destination
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    cover_image_url: str = raw_data.cover_image_url
    travel_type: str = raw_data.travel_type
    status: str = raw_data.status
    is_public: Union[int, float] = raw_data.is_public
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.id == id))
    trips_edited_record = query.first()

    if trips_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "user_id": user_id,
            "end_date": end_date,
            "is_public": is_public,
            "start_date": start_date,
            "description": description,
            "destination": destination,
            "travel_type": travel_type,
            "created_at_dt": created_at_dt,
            "cover_image_url": cover_image_url,
        }.items():
            setattr(trips_edited_record, key, value)

        db.commit()

        db.refresh(trips_edited_record)

        trips_edited_record = (
            trips_edited_record.to_dict()
            if hasattr(trips_edited_record, "to_dict")
            else vars(trips_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_edited_record": trips_edited_record},
    }
    return res


async def delete_trips_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Trips)
    query = query.filter(and_(models.Trips.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trips_deleted = record_to_delete.to_dict()
    else:
        trips_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trips_deleted": trips_deleted},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def post_log_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostLogEntries,
):
    trip_id: Union[int, float] = raw_data.trip_id
    title: str = raw_data.title
    body_text: str = raw_data.body_text
    entry_date: str = convert_to_datetime(raw_data.entry_date)
    location_name: str = raw_data.location_name
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    mood_tag: str = raw_data.mood_tag
    activity_tags: str = raw_data.activity_tags
    weather: str = raw_data.weather
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "trip_id": trip_id,
        "weather": weather,
        "latitude": latitude,
        "mood_tag": mood_tag,
        "body_text": body_text,
        "longitude": longitude,
        "entry_date": entry_date,
        "activity_tags": activity_tags,
        "created_at_dt": created_at_dt,
        "location_name": location_name,
    }
    new_log_entries = models.LogEntries(**record_to_be_added)
    db.add(new_log_entries)
    db.commit()
    db.refresh(new_log_entries)
    log_entries_inserted_record = new_log_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"log_entries_inserted_record": log_entries_inserted_record},
    }
    return res


async def put_log_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLogEntriesId,
):
    id: str = raw_data.id
    trip_id: Union[int, float] = raw_data.trip_id
    title: str = raw_data.title
    body_text: str = raw_data.body_text
    entry_date: str = convert_to_datetime(raw_data.entry_date)
    location_name: str = raw_data.location_name
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    mood_tag: str = raw_data.mood_tag
    activity_tags: str = raw_data.activity_tags
    weather: str = raw_data.weather
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LogEntries)
    query = query.filter(and_(models.LogEntries.id == id))
    log_entries_edited_record = query.first()

    if log_entries_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "trip_id": trip_id,
            "weather": weather,
            "latitude": latitude,
            "mood_tag": mood_tag,
            "body_text": body_text,
            "longitude": longitude,
            "entry_date": entry_date,
            "activity_tags": activity_tags,
            "created_at_dt": created_at_dt,
            "location_name": location_name,
        }.items():
            setattr(log_entries_edited_record, key, value)

        db.commit()

        db.refresh(log_entries_edited_record)

        log_entries_edited_record = (
            log_entries_edited_record.to_dict()
            if hasattr(log_entries_edited_record, "to_dict")
            else vars(log_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"log_entries_edited_record": log_entries_edited_record},
    }
    return res


async def delete_log_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LogEntries)
    query = query.filter(and_(models.LogEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        log_entries_deleted = record_to_delete.to_dict()
    else:
        log_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"log_entries_deleted": log_entries_deleted},
    }
    return res


async def delete_media_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Media)
    query = query.filter(and_(models.Media.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        media_deleted = record_to_delete.to_dict()
    else:
        media_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_deleted": media_deleted},
    }
    return res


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

    secret_key = """6nC8ZbWpalecOGP8XsYxsDwunA_98qnfIfDv_xpQcRA="""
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
