"""
Wikipedia client for fetching place descriptions.
Tries English first, then falls back to local language based on country.
"""
import time
import logging
from typing import Optional, Tuple

from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langdetect import detect, DetectorFactory

from config import PipelineConfig
from database import Database

DetectorFactory.seed = 0

logger = logging.getLogger(__name__)


class WikipediaClient:
    """Wikipedia client with multi-language support and caching."""

    _wiki_runners: dict = {}

    def __init__(self, config: PipelineConfig, db: Database):
        self.config = config
        self.db = db
        self._request_count = 0
        self._get_runner("en")

    @property
    def request_count(self) -> int:
        return self._request_count

    def _get_runner(self, lang: str) -> WikipediaQueryRun:
        if lang not in self._wiki_runners:
            wrapper = WikipediaAPIWrapper(
                top_k_results=self.config.wiki_top_k_results,
                doc_content_chars_max=self.config.wiki_max_content_chars,
                lang=lang,
            )
            self._wiki_runners[lang] = WikipediaQueryRun(api_wrapper=wrapper)
            logger.debug(f"Initialized Wikipedia runner for language: {lang}")
        return self._wiki_runners[lang]

    @staticmethod
    def get_clean_intro(text: str) -> str:
        if "==" in text:
            return text.split("==")[0].strip()
        return text.strip()

    @staticmethod
    def detect_language(text: str) -> str:
        try:
            return detect(text).upper()
        except Exception:
            return "UNKNOWN"

    def fetch_summary(
        self,
        place_name: str,
        city_name: str,
        country_name: str,
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Fetch Wikipedia summary for a place.
        Returns (summary_text, language_code) or (None, None).
        """
        # Check cache first
        cached = self.db.get_cached_wikipedia(place_name, city_name, "en")
        if cached and cached.get("summary"):
            logger.debug(f"Cache hit for '{place_name}' in {city_name}")
            return cached["summary"], cached["language"]

        # Determine languages to try
        languages = ["en"]
        fallbacks = self.config.get_fallback_languages(country_name)
        seen = {"en"}
        for lang in fallbacks:
            if lang not in seen:
                seen.add(lang)
                languages.append(lang)

        match_name = place_name.split(",")[0].lower().strip()

        for lang in languages:
            summary, detected_lang = self._try_language(
                place_name, city_name, match_name, lang
            )
            if summary:
                self.db.cache_wikipedia(
                    place_name, city_name, country_name,
                    detected_lang, summary,
                )
                return summary, detected_lang

        logger.debug(
            f"No Wikipedia article found for '{place_name}' in {city_name}"
        )
        return None, None

    def fetch_and_attach(
        self,
        place: 'Place',
        country_name: str,
    ) -> bool:
        """
        Fetch Wikipedia for a single Place and attach the result
        directly to the Place object's wikipedia_summary and
        wikipedia_language fields.

        Returns True if Wikipedia content was found and attached.
        """
        if place.wikipedia_summary:
            return True  # Already has Wikipedia

        summary, lang = self.fetch_summary(
            place.name,
            place.city_name or "",
            country_name,
        )

        if summary:
            place.wikipedia_summary = summary
            place.wikipedia_language = lang
            return True

        return False

    def _try_language(
        self,
        place_name: str,
        city_name: str,
        match_name: str,
        lang: str,
    ) -> Tuple[Optional[str], Optional[str]]:
        try:
            runner = self._get_runner(lang)
            query = f"{place_name}, {city_name}"

            self._request_count += 1
            result = runner.run(query)

            not_found_patterns = [
                "No good Wikipedia Search Result was found",
                "Kein passender Wikipedia",
                "No se encontró",
                "Aucun résultat",
                "結果が見つかりません",
            ]

            if any(
                pattern.lower() in result.lower()
                for pattern in not_found_patterns
            ):
                return None, None

            # Primary match: place name in first 500 chars
            if match_name in result[:500].lower():
                clean_text = self.get_clean_intro(result)
                if clean_text and len(clean_text) > 50:
                    detected_lang = self.detect_language(clean_text)
                    logger.debug(
                        f"Found Wikipedia ({lang}/{detected_lang}) for "
                        f"'{place_name}': {len(clean_text)} chars"
                    )
                    return clean_text, detected_lang

            # Secondary match: multiple significant words match
            name_parts = match_name.split()
            if len(name_parts) > 1:
                significant_words = [w for w in name_parts if len(w) > 3]
                if significant_words:
                    matches = sum(
                        1
                        for w in significant_words
                        if w in result[:500].lower()
                    )
                    if matches >= min(2, len(significant_words)):
                        clean_text = self.get_clean_intro(result)
                        if clean_text and len(clean_text) > 50:
                            detected_lang = self.detect_language(clean_text)
                            return clean_text, detected_lang

            return None, None

        except Exception as e:
            logger.warning(
                f"Wikipedia error ({lang}) for '{place_name}': {e}"
            )
            return None, None

    def enrich_places_batch(
        self,
        places: list,
        country_name: str,
        delay: Optional[float] = None,
    ) -> int:
        """
        Enrich a batch of places with Wikipedia summaries.
        Used for standalone Wikipedia enrichment runs.

        Args:
            places: List of dicts with 'id', 'name', 'city_name', etc.
            country_name: Country name for language fallback
            delay: Delay between requests

        Returns:
            Number of places successfully enriched.
        """
        if delay is None:
            delay = self.config.wiki_delay

        enriched = 0
        total = len(places)

        for i, place in enumerate(places):
            place_name = place["name"]
            city_name = place["city_name"]
            place_id = place["id"]

            logger.debug(
                f"Wikipedia [{i+1}/{total}]: {place_name} in {city_name}"
            )

            summary, lang = self.fetch_summary(
                place_name, city_name, country_name
            )

            if summary:
                self.db.update_place_wikipedia(place_id, summary, lang)
                enriched += 1
                logger.info(
                    f"  ✓ Wikipedia ({lang}): {place_name} "
                    f"({len(summary)} chars)"
                )
            else:
                logger.debug(f"  ✗ No Wikipedia: {place_name}")

            if delay > 0 and i < total - 1:
                time.sleep(delay)

        return enriched