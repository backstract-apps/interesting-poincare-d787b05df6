from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class LogEntries(BaseModel):
    trip_id: int
    title: Optional[str]=None
    body_text: Optional[str]=None
    entry_date: Optional[str]=None
    location_name: Optional[str]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    mood_tag: Optional[str]=None
    activity_tags: Optional[str]=None
    weather: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadLogEntries(BaseModel):
    trip_id: int
    title: Optional[str]=None
    body_text: Optional[str]=None
    entry_date: Optional[str]=None
    location_name: Optional[str]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    mood_tag: Optional[str]=None
    activity_tags: Optional[str]=None
    weather: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Media(BaseModel):
    trip_id: int
    entry_id: Optional[Union[int, float]]=None
    url: str
    caption: Optional[str]=None
    taken_at_dt: Optional[Any]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadMedia(BaseModel):
    trip_id: int
    entry_id: Optional[Union[int, float]]=None
    url: str
    caption: Optional[str]=None
    taken_at_dt: Optional[Any]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Places(BaseModel):
    trip_id: int
    name: str
    category: Optional[str]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    rating: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    visited_on: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPlaces(BaseModel):
    trip_id: int
    name: str
    category: Optional[str]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    rating: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    visited_on: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    home_country: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    home_country: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TripStats(BaseModel):
    user_id: int
    total_trips: Optional[Union[int, float]]=None
    total_countries: Optional[Union[int, float]]=None
    total_cities: Optional[Union[int, float]]=None
    total_travel_days: Optional[Union[int, float]]=None
    total_places_visited: Optional[Union[int, float]]=None
    most_visited_region: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadTripStats(BaseModel):
    user_id: int
    total_trips: Optional[Union[int, float]]=None
    total_countries: Optional[Union[int, float]]=None
    total_cities: Optional[Union[int, float]]=None
    total_travel_days: Optional[Union[int, float]]=None
    total_places_visited: Optional[Union[int, float]]=None
    most_visited_region: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Trips(BaseModel):
    user_id: int
    title: str
    description: Optional[str]=None
    destination: Optional[str]=None
    start_date: Optional[str]=None
    end_date: Optional[str]=None
    cover_image_url: Optional[str]=None
    travel_type: Optional[str]=None
    status: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadTrips(BaseModel):
    user_id: int
    title: str
    description: Optional[str]=None
    destination: Optional[str]=None
    start_date: Optional[str]=None
    end_date: Optional[str]=None
    cover_image_url: Optional[str]=None
    travel_type: Optional[str]=None
    status: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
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




class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMedia(BaseModel):
    trip_id: Union[int, float] = Field(...)
    entry_id: Optional[Union[int, float]]=None
    url: str = Field(..., max_length=500)
    caption: Optional[str]=None
    taken_at_dt: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMediaId(BaseModel):
    id: str = Field(..., max_length=100)
    trip_id: Union[int, float] = Field(...)
    entry_id: Optional[Union[int, float]]=None
    url: str = Field(..., max_length=500)
    caption: Optional[str]=None
    taken_at_dt: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: int = Field(...)
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    home_country: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    home_country: Optional[str]=None
    created_at_dt: Optional[str]=None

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



class PostPlaces(BaseModel):
    trip_id: int = Field(...)
    name: str = Field(..., max_length=255)
    category: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    rating: Optional[int]=None
    notes: Optional[str]=None
    visited_on: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlacesId(BaseModel):
    id: str = Field(..., max_length=100)
    trip_id: int = Field(...)
    name: str = Field(..., max_length=255)
    category: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    rating: Optional[int]=None
    notes: Optional[str]=None
    visited_on: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTripStats(BaseModel):
    user_id: int = Field(...)
    total_trips: Optional[int]=None
    total_countries: Optional[int]=None
    total_cities: Optional[int]=None
    total_travel_days: Optional[int]=None
    total_places_visited: Optional[int]=None
    most_visited_region: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTripStatsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    total_trips: Optional[Union[int, float]]=None
    total_countries: Optional[Union[int, float]]=None
    total_cities: Optional[Union[int, float]]=None
    total_travel_days: Optional[Union[int, float]]=None
    total_places_visited: Optional[Union[int, float]]=None
    most_visited_region: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTrips(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    destination: Optional[str]=None
    start_date: Optional[str]=None
    end_date: Optional[str]=None
    cover_image_url: Optional[str]=None
    travel_type: Optional[str]=None
    status: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTripsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    destination: Optional[str]=None
    start_date: Optional[str]=None
    end_date: Optional[str]=None
    cover_image_url: Optional[str]=None
    travel_type: Optional[str]=None
    status: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLogEntries(BaseModel):
    trip_id: Union[int, float] = Field(...)
    title: Optional[str]=None
    body_text: Optional[str]=None
    entry_date: Optional[str]=None
    location_name: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    mood_tag: Optional[str]=None
    activity_tags: Optional[str]=None
    weather: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLogEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    trip_id: Union[int, float] = Field(...)
    title: Optional[str]=None
    body_text: Optional[str]=None
    entry_date: Optional[str]=None
    location_name: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    mood_tag: Optional[str]=None
    activity_tags: Optional[str]=None
    weather: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetMediaIdQueryParams(BaseModel):
    """Query parameter validation for get_media_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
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


class GetPlacesIdQueryParams(BaseModel):
    """Query parameter validation for get_places_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlacesIdQueryParams(BaseModel):
    """Query parameter validation for delete_places_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTripStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_trip_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTripStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_trip_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTripsIdQueryParams(BaseModel):
    """Query parameter validation for get_trips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLogEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_log_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTripsIdQueryParams(BaseModel):
    """Query parameter validation for delete_trips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLogEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_log_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMediaIdQueryParams(BaseModel):
    """Query parameter validation for delete_media_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
