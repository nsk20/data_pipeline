"""
Google Places API (New) client for searching places.
Uses the Text Search (New) endpoint.
Now fetches editorialSummary and regularOpeningHours.
"""
import requests
import time
import json
import logging
from typing import List, Optional, Dict, Any

from models import Place
from config import PipelineConfig

logger = logging.getLogger(__name__)


class GooglePlacesClient:
    """Client for Google Places API (New) Text Search."""

    BASE_URL = "https://places.googleapis.com/v1/places:searchText"

    # Fields to request from the API — includes editorial summary + hours
    DEFAULT_FIELD_MASK = ",".join([
        "places.id",
        "places.displayName",
        "places.formattedAddress",
        "places.location",
        "places.rating",
        "places.userRatingCount",
        "places.types",
        "places.googleMapsUri",
        "places.editorialSummary",
        "places.regularOpeningHours",
        "nextPageToken"
    ])

    def __init__(self, config: PipelineConfig):
        self.config = config
        self.api_key = config.google_api_key
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self.api_key,
            "X-Goog-FieldMask": self.DEFAULT_FIELD_MASK
        })
        self._request_count = 0

    @property
    def request_count(self) -> int:
        return self._request_count

    def search_places(
        self,
        query: str,
        city_name: str,
        country_name: str,
        city_id: int,
        category_name: str,
        category_group: str,
        max_results: Optional[int] = None
    ) -> List[Place]:
        """
        Search for places using text query.
        Returns list of Place objects with editorial summaries and opening hours.

        Args:
            query: The search query template (e.g., "Museums and Art Galleries")
            city_name: Name of the city
            country_name: Name of the country
            city_id: ID of the city from CSV
            category_name: Category name for labeling
            category_group: Category group for labeling
            max_results: Maximum number of results (default from config)
        """
        if max_results is None:
            max_results = self.config.google_places_max_results_per_query

        full_query = f"{query} in {city_name}, {country_name}"
        logger.info(f"Searching: {full_query}")

        all_places = []
        next_token = None
        pages_fetched = 0

        while len(all_places) < max_results:
            payload = {
                "textQuery": full_query,
                "pageSize": min(self.config.google_places_page_size,
                              max_results - len(all_places))
            }

            if next_token:
                payload["pageToken"] = next_token

            try:
                response = self.session.post(self.BASE_URL, json=payload)
                self._request_count += 1

                if response.status_code == 429:
                    logger.warning("Rate limited. Waiting 30 seconds...")
                    time.sleep(30)
                    continue

                if response.status_code != 200:
                    logger.error(
                        f"Google Places API error {response.status_code}: "
                        f"{response.text[:500]}"
                    )
                    break

                data = response.json()
                pages_fetched += 1

                if "places" in data:
                    for place_data in data["places"]:
                        place = self._parse_place(
                            place_data, city_id, city_name, country_name,
                            category_name, category_group, full_query
                        )
                        all_places.append(place)

                    logger.debug(
                        f"  Page {pages_fetched}: {len(data['places'])} results "
                        f"(total: {len(all_places)})"
                    )
                else:
                    logger.debug(f"  No places found for: {full_query}")
                    break

                # Get next page token
                next_token = data.get("nextPageToken")
                if not next_token:
                    break

                # Wait before fetching next page
                time.sleep(self.config.google_places_page_delay)

            except requests.exceptions.RequestException as e:
                logger.error(f"Request error for '{full_query}': {e}")
                break
            except json.JSONDecodeError as e:
                logger.error(f"JSON decode error for '{full_query}': {e}")
                break

        logger.info(
            f"  Found {len(all_places)} places for '{query}' in {city_name}"
        )
        return all_places

    def _parse_place(
        self,
        data: Dict[str, Any],
        city_id: int,
        city_name: str,
        country_name: str,
        category_name: str,
        category_group: str,
        query_used: str
    ) -> Place:
        """Parse a Google Places API response into a Place object."""
        display_name = data.get("displayName", {})
        location = data.get("location", {})

        # ── Editorial Summary ─────────────────────────────────────
        editorial_summary = (
            data.get("editorialSummary", {}).get("text")
            or "No summary available"
        )

        # ── Opening Hours ─────────────────────────────────────────
        hours_list = (
            data.get("regularOpeningHours", {}).get("weekdayDescriptions", [])
        )
        opening_hours = " | ".join(hours_list) if hours_list else "Hours not listed"

        return Place(
            google_place_id=data.get("id"),
            name=display_name.get("text", "Unknown"),
            formatted_address=data.get("formattedAddress"),
            city_id=city_id,
            city_name=city_name,
            country_name=country_name,
            category_name=category_name,
            category_group=category_group,
            query_used=query_used,
            latitude=location.get("latitude"),
            longitude=location.get("longitude"),
            rating=data.get("rating"),
            user_ratings_total=data.get("userRatingCount"),
            types=json.dumps(data.get("types", [])) if data.get("types") else None,
            editorial_summary=editorial_summary,
            opening_hours=opening_hours
        )

    def health_check(self) -> bool:
        """Test if the API key is valid with a simple query."""
        try:
            payload = {
                "textQuery": "Eiffel Tower Paris",
                "pageSize": 1
            }
            response = self.session.post(self.BASE_URL, json=payload)
            self._request_count += 1

            if response.status_code == 200:
                data = response.json()
                if "places" in data and len(data["places"]) > 0:
                    logger.info("Google Places API health check: OK")
                    return True

            logger.error(
                f"Google Places API health check failed: "
                f"{response.status_code} - {response.text[:200]}"
            )
            return False

        except Exception as e:
            logger.error(f"Google Places API health check error: {e}")
            return False