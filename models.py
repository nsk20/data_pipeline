"""
Data models for the pipeline.
"""
from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime


@dataclass
class City:
    """Represents a city from the CSV file."""
    city_id: int
    city_name: str
    state_id: Optional[int] = None
    state_name: Optional[str] = None
    state_code: Optional[str] = None
    country_id: Optional[int] = None
    timezone: Optional[str] = None
    country_name: Optional[str] = None
    iso2: Optional[str] = None
    iso3: Optional[str] = None
    phonecode: Optional[str] = None
    capital: Optional[str] = None
    currency: Optional[str] = None
    subregion_id: Optional[int] = None
    subregion_name: Optional[str] = None
    region_id: Optional[int] = None
    region_name: Optional[str] = None


@dataclass
class Place:
    """Represents a place discovered via Google Places API."""
    place_id: Optional[int] = None  # DB auto-increment
    google_place_id: Optional[str] = None
    name: str = ""
    formatted_address: Optional[str] = None
    city_id: Optional[int] = None
    city_name: Optional[str] = None
    country_name: Optional[str] = None
    category_name: Optional[str] = None
    category_group: Optional[str] = None
    query_used: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    rating: Optional[float] = None
    user_ratings_total: Optional[int] = None
    types: Optional[str] = None  # JSON string of Google place types
    editorial_summary: Optional[str] = None  # Google's editorial summary
    opening_hours: Optional[str] = None  # Formatted opening hours string
    wikipedia_summary: Optional[str] = None
    wikipedia_language: Optional[str] = None
    wikipedia_url: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass
class PipelineProgress:
    """Tracks pipeline progress for resumability."""
    id: Optional[int] = None
    country_name: str = ""
    city_id: int = 0
    city_name: str = ""
    category_group: Optional[str] = None
    category_name: Optional[str] = None
    status: str = "pending"  # pending, in_progress, completed, failed
    places_found: int = 0
    error_message: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None