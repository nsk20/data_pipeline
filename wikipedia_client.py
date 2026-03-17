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

# Ensures consistent language detection results
DetectorFactory.seed = 0

logger = logging.getLogger(__name__)


class WikipediaClient:
    """Wikipedia client with multi-language support and caching."""
    
    # Cache of WikipediaQueryRun instances by language code
    _wiki_runners: dict = {}
    
    def __init__(self, config: PipelineConfig, db: Database):
        self.config = config
        self.db = db
        self._request_count = 0
        
        # Always initialize English
        self._get_runner("en")
    
    @property
    def request_count(self) -> int:
        return self._request_count
    
    def _get_runner(self, lang: str) -> WikipediaQueryRun:
        """Get or create a WikipediaQueryRun instance for a language."""
        if lang not in self._wiki_runners:
            wrapper = WikipediaAPIWrapper(
                top_k_results=self.config.wiki_top_k_results,
                doc_content_chars_max=self.config.wiki_max_content_chars,
                lang=lang
            )
            self._wiki_runners[lang] = WikipediaQueryRun(api_wrapper=wrapper)
            logger.debug(f"Initialized Wikipedia runner for language: {lang}")
        return self._wiki_runners[lang]
    
    @staticmethod
    def get_clean_intro(text: str) -> str:
        """Extract the introduction section (before first heading)."""
        if "==" in text:
            return text.split("==")[0].strip()
        return text.strip()
    
    @staticmethod
    def detect_language(text: str) -> str:
        """Detect the language of a text."""
        try:
            return detect(text).upper()
        except Exception:
            return "UNKNOWN"
    
    def fetch_summary(
        self,
        place_name: str,
        city_name: str,
        country_name: str
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Fetch Wikipedia summary for a place.
        
        Returns:
            Tuple of (summary_text, language_code) or (None, None) if not found.
        """
        # Check cache first
        cached = self.db.get_cached_wikipedia(place_name, city_name, "en")
        if cached and cached.get("summary"):
            logger.debug(f"Cache hit for '{place_name}' in {city_name}")
            return cached["summary"], cached["language"]
        
        # Determine languages to try
        languages_to_try = ["en"]
        fallbacks = self.config.get_fallback_languages(country_name)
        languages_to_try.extend(fallbacks)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_languages = []
        for lang in languages_to_try:
            if lang not in seen:
                seen.add(lang)
                unique_languages.append(lang)
        
        match_name = place_name.split(",")[0].lower().strip()
        
        for lang in unique_languages:
            summary, detected_lang = self._try_language(
                place_name, city_name, match_name, lang
            )
            if summary:
                # Cache the result
                self.db.cache_wikipedia(
                    place_name, city_name, country_name, 
                    detected_lang, summary
                )
                return summary, detected_lang
        
        logger.debug(f"No Wikipedia article found for '{place_name}' in {city_name}")
        return None, None
    
    def _try_language(
        self,
        place_name: str,
        city_name: str,
        match_name: str,
        lang: str
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Try to fetch Wikipedia summary in a specific language.
        
        Returns:
            Tuple of (summary_text, detected_language) or (None, None).
        """
        try:
            runner = self._get_runner(lang)
            query = f"{place_name}, {city_name}"
            
            self._request_count += 1
            result = runner.run(query)
            
            # Check for "not found" messages in various languages
            not_found_patterns = [
                "No good Wikipedia Search Result was found",
                "Kein passender Wikipedia",
                "No se encontró",
                "Aucun résultat",
                "結果が見つかりません",
            ]
            
            if any(pattern.lower() in result.lower() for pattern in not_found_patterns):
                return None, None
            
            # Verify the result is about the right place
            # Check if the place name appears in the first 500 chars
            if match_name in result[:500].lower():
                clean_text = self.get_clean_intro(result)
                if clean_text and len(clean_text) > 50:  # Minimum quality check
                    detected_lang = self.detect_language(clean_text)
                    logger.debug(
                        f"Found Wikipedia ({lang}/{detected_lang}) for "
                        f"'{place_name}': {len(clean_text)} chars"
                    )
                    return clean_text, detected_lang
            
            # If exact match fails, try a more lenient check
            # Sometimes the Wikipedia article uses a different name format
            name_parts = match_name.split()
            if len(name_parts) > 1:
                # Check if at least the first two significant words match
                significant_words = [w for w in name_parts if len(w) > 3]
                if significant_words:
                    matches = sum(
                        1 for w in significant_words 
                        if w in result[:500].lower()
                    )
                    if matches >= min(2, len(significant_words)):
                        clean_text = self.get_clean_intro(result)
                        if clean_text and len(clean_text) > 50:
                            detected_lang = self.detect_language(clean_text)
                            return clean_text, detected_lang
            
            return None, None
            
        except Exception as e:
            logger.warning(f"Wikipedia error ({lang}) for '{place_name}': {e}")
            return None, None
    
    def enrich_places_batch(
        self,
        places: list,
        country_name: str,
        delay: Optional[float] = None
    ) -> int:
        """
        Enrich a batch of places with Wikipedia summaries.
        
        Args:
            places: List of dicts with 'id', 'name', 'city_name', 'country_name'
            country_name: Country name for language fallback
            delay: Delay between requests (default from config)
            
        Returns:
            Number of places successfully enriched.
        """
        if delay is None:
            delay = self.config.wiki_delay
        
        enriched = 0
        total = len(places)
        
        for i, place in enumerate(places):
            place_name = place['name']
            city_name = place['city_name']
            place_id = place['id']
            
            logger.debug(
                f"Wikipedia [{i+1}/{total}]: {place_name} in {city_name}"
            )
            
            summary, lang = self.fetch_summary(place_name, city_name, country_name)
            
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