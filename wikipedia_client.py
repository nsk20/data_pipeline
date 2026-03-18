"""
Wikipedia client for fetching place descriptions.

Matching strategy (in order):
  1. Search "{place_name}" — check if the returned PAGE TITLE closely
     matches the place name (not just body text)
  2. Search "{place_name} {city_name}" — same title check
  3. Search "{place_name} {country_name}" — same title check
  4. Repeat steps 1-3 in fallback languages

Title matching uses fuzzy comparison to handle minor differences like:
  "New National Museum of Monaco" vs "New National Museum of Monaco - Villa Paloma"
"""
import re
import time
import logging
from typing import Optional, Tuple, List
from difflib import SequenceMatcher

from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langdetect import detect, DetectorFactory

from config import PipelineConfig
from database import Database

DetectorFactory.seed = 0

logger = logging.getLogger(__name__)


# Words to ignore when comparing titles (too generic)
STOP_WORDS = {
    "the", "a", "an", "of", "in", "at", "on", "and", "or", "de",
    "la", "le", "les", "du", "des", "el", "los", "las", "das",
    "der", "die", "von", "und", "di", "del", "il", "al",
}


class WikipediaClient:
    """Wikipedia client with strict title-based matching."""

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
                top_k_results=1,
                doc_content_chars_max=self.config.wiki_max_content_chars,
                lang=lang,
            )
            self._wiki_runners[lang] = WikipediaQueryRun(api_wrapper=wrapper)
            logger.debug(f"Initialized Wikipedia runner for: {lang}")
        return self._wiki_runners[lang]

    # ══════════════════════════════════════════════════════════════
    #  PUBLIC API
    # ══════════════════════════════════════════════════════════════

    def fetch_summary(
        self,
        place_name: str,
        city_name: str,
        country_name: str,
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Fetch Wikipedia summary for a place.
        Returns (summary_text, language_code) or (None, None).

        Uses strict title matching to avoid returning wrong articles.
        """
        # Check cache first
        cached = self.db.get_cached_wikipedia(place_name, city_name, "en")
        if cached and cached.get("summary"):
            logger.debug(f"Wiki cache hit: '{place_name}'")
            return cached["summary"], cached["language"]

        # Build language list
        languages = self._build_language_list(country_name)

        # Build query variants (most specific → least specific)
        query_variants = self._build_query_variants(
            place_name, city_name, country_name
        )

        # Try each language
        for lang in languages:
            for query in query_variants:
                summary, page_title, detected_lang = self._search_and_validate(
                    query=query,
                    place_name=place_name,
                    lang=lang,
                )
                if summary:
                    # Cache the result
                    self.db.cache_wikipedia(
                        place_name, city_name, country_name,
                        detected_lang, summary,
                    )
                    logger.debug(
                        f"Wiki match: '{place_name}' → "
                        f"page '{page_title}' ({detected_lang})"
                    )
                    return summary, detected_lang

        logger.debug(f"No Wikipedia match for '{place_name}' in {city_name}")
        return None, None

    def fetch_and_attach(self, place, country_name: str) -> bool:
        """
        Fetch Wikipedia for a single Place object and attach inline.
        Returns True if content was found and attached.
        """
        if place.wikipedia_summary:
            return True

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

    def enrich_places_batch(
        self,
        places: list,
        country_name: str,
        delay: Optional[float] = None,
    ) -> int:
        """Enrich a batch of place dicts from DB with Wikipedia."""
        if delay is None:
            delay = self.config.wiki_delay

        enriched = 0
        total = len(places)

        for i, place in enumerate(places):
            place_name = place["name"]
            city_name = place["city_name"]
            place_id = place["id"]

            summary, lang = self.fetch_summary(
                place_name, city_name, country_name
            )

            if summary:
                self.db.update_place_wikipedia(place_id, summary, lang)
                enriched += 1
                logger.info(
                    f"  ✓ Wiki ({lang}): {place_name} "
                    f"({len(summary)} chars)"
                )

            if delay > 0 and i < total - 1:
                time.sleep(delay)

        return enriched

    # ══════════════════════════════════════════════════════════════
    #  QUERY BUILDING
    # ══════════════════════════════════════════════════════════════

    def _build_language_list(self, country_name: str) -> List[str]:
        """Build ordered list of languages to try."""
        languages = ["en"]
        fallbacks = self.config.get_fallback_languages(country_name)
        seen = {"en"}
        for lang in fallbacks:
            if lang not in seen:
                seen.add(lang)
                languages.append(lang)
        return languages

    @staticmethod
    def _build_query_variants(
        place_name: str, city_name: str, country_name: str
    ) -> List[str]:
        """
        Build a list of search queries from most specific to least.

        Example for "New National Museum of Monaco - Villa Paloma":
          1. "New National Museum of Monaco - Villa Paloma"
          2. "New National Museum of Monaco Villa Paloma"  (no dash)
          3. "New National Museum of Monaco"  (before dash/comma)
          4. "New National Museum of Monaco Larvotto"
          5. "New National Museum of Monaco Monaco"
        """
        variants = []

        # Clean the place name
        clean_name = place_name.strip()

        # 1. Exact name
        variants.append(clean_name)

        # 2. Name without special separators (dash, pipe, etc.)
        simplified = re.sub(r'\s*[-–—|/]\s*', ' ', clean_name).strip()
        simplified = re.sub(r'\s+', ' ', simplified)
        if simplified != clean_name:
            variants.append(simplified)

        # 3. Name before first separator (take the main part)
        main_part = re.split(r'\s*[-–—,|/]\s*', clean_name)[0].strip()
        if main_part and main_part != clean_name and len(main_part) > 5:
            variants.append(main_part)

        # 4. Main part + city
        if city_name and city_name.strip():
            city = city_name.strip()
            if main_part:
                variant_city = f"{main_part} {city}"
                if variant_city not in variants:
                    variants.append(variant_city)

        # 5. Main part + country
        if country_name and country_name.strip():
            country = country_name.strip()
            if main_part:
                variant_country = f"{main_part} {country}"
                if variant_country not in variants:
                    variants.append(variant_country)

        # Deduplicate while preserving order
        seen = set()
        unique = []
        for v in variants:
            v_lower = v.lower()
            if v_lower not in seen:
                seen.add(v_lower)
                unique.append(v)

        return unique

    # ══════════════════════════════════════════════════════════════
    #  SEARCH + VALIDATION
    # ══════════════════════════════════════════════════════════════

    def _search_and_validate(
        self,
        query: str,
        place_name: str,
        lang: str,
    ) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        """
        Search Wikipedia and validate the result matches the place.

        Returns (summary, page_title, language) or (None, None, None).
        """
        try:
            runner = self._get_runner(lang)
            self._request_count += 1
            raw_result = runner.run(query)

            # Check for "not found" messages
            if self._is_not_found(raw_result):
                return None, None, None

            # Extract the page title from the result
            page_title = self._extract_page_title(raw_result)

            if not page_title:
                return None, None, None

            # ── STRICT TITLE VALIDATION ───────────────────────────
            if not self._is_title_match(place_name, page_title):
                logger.debug(
                    f"  Wiki title mismatch: "
                    f"searched '{place_name}' → got '{page_title}'"
                )
                return None, None, None

            # Extract clean intro text
            clean_text = self._extract_clean_intro(raw_result)

            if not clean_text or len(clean_text) < 50:
                return None, None, None

            detected_lang = self._detect_language(clean_text)

            return clean_text, page_title, detected_lang

        except Exception as e:
            logger.warning(f"Wiki error ({lang}) for '{query}': {e}")
            return None, None, None

    # ══════════════════════════════════════════════════════════════
    #  TITLE MATCHING (the core fix)
    # ══════════════════════════════════════════════════════════════

    @classmethod
    def _is_title_match(cls, place_name: str, page_title: str) -> bool:
        # Normalize both strings
        norm_place = cls._normalize_for_matching(place_name)
        norm_title = cls._normalize_for_matching(page_title)

        if not norm_place or not norm_title:
            return False

        # ── Strategy 1: Near-exact match ──────────────────────────
        if norm_place == norm_title:
            return True

        # ── Strategy 2: Containment with length check ─────────────
        # The page title should be a substantial portion of the place name
        # to count as containment (avoids "Kapoor" matching
        # "Sky Mirror by Anish Kapoor")
        if norm_title in norm_place:
            # Title must be at least 50% of the place name length
            if len(norm_title) >= len(norm_place) * 0.5:
                return True

        # Get the main part of the place name (before separators)
        main_part = cls._normalize_for_matching(
            re.split(r'\s*[-–—,|/]\s*', place_name)[0]
        )

        if main_part:
            # Main part of place name is in the title
            if main_part in norm_title:
                return True
            # Title is in the main part AND is substantial
            if norm_title in main_part:
                if len(norm_title) >= len(main_part) * 0.5:
                    return True

        # ── Strategy 3: Significant word overlap ─────────────────
        place_words = cls._get_significant_words(place_name)
        title_words = cls._get_significant_words(page_title)

        if place_words and title_words:
            overlap = place_words & title_words
            place_coverage = len(overlap) / len(place_words)
            title_coverage = len(overlap) / len(title_words)

            # If title is very short (1-2 significant words), it must
            # be fully contained AND cover most of the place name
            if len(title_words) <= 2:
                if title_coverage >= 1.0 and place_coverage >= 0.5:
                    return True
                return False

            # Both directions must have decent coverage
            if place_coverage >= 0.6 and title_coverage >= 0.5:
                return True

        # ── Strategy 4: Fuzzy string matching ─────────────────────
        ratio = SequenceMatcher(None, norm_place, norm_title).ratio()
        if ratio >= 0.75:
            return True

        if main_part:
            ratio_main = SequenceMatcher(
                None, main_part, norm_title
            ).ratio()
            if ratio_main >= 0.75:
                return True

        return False

    @staticmethod
    def _normalize_for_matching(text: str) -> str:
        """Normalize text for comparison."""
        if not text:
            return ""
        text = text.lower().strip()
        # Remove content in parentheses: "Aachen (city)" → "aachen"
        text = re.sub(r'\([^)]*\)', '', text)
        # Remove special characters but keep spaces
        text = re.sub(r'[^\w\s]', ' ', text)
        # Collapse whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    @classmethod
    def _get_significant_words(cls, text: str) -> set:
        """
        Extract significant words from text (removing stop words
        and very short words).
        """
        normalized = cls._normalize_for_matching(text)
        words = set(normalized.split())
        # Remove stop words and very short words (≤ 2 chars)
        significant = {
            w for w in words
            if w not in STOP_WORDS and len(w) > 2
        }
        return significant

    # ══════════════════════════════════════════════════════════════
    #  RESULT PARSING
    # ══════════════════════════════════════════════════════════════

    @staticmethod
    def _extract_page_title(result: str) -> Optional[str]:
        """
        Extract the Wikipedia page title from the LangChain result.

        LangChain's WikipediaQueryRun returns text in the format:
          "Page: <title>\nSummary: <text>"
        """
        if not result:
            return None

        # Try "Page: <title>" pattern
        match = re.match(r'^Page:\s*(.+?)(?:\n|$)', result, re.IGNORECASE)
        if match:
            title = match.group(1).strip()
            if title:
                return title

        # Sometimes the format is different; try to find it
        for line in result.split('\n')[:5]:
            if line.lower().startswith('page:'):
                title = line.split(':', 1)[1].strip()
                if title:
                    return title

        return None

    @staticmethod
    def _extract_clean_intro(result: str) -> Optional[str]:
        """
        Extract the clean introductory text from the Wikipedia result.
        Removes the "Page:" and "Summary:" prefixes.
        """
        if not result:
            return None

        text = result

        # Remove "Page: ..." line
        text = re.sub(r'^Page:.*?\n', '', text, flags=re.IGNORECASE)

        # Remove "Summary: " prefix
        text = re.sub(r'^Summary:\s*', '', text, flags=re.IGNORECASE)

        # Take only the intro (before first section heading)
        if "==" in text:
            text = text.split("==")[0]

        text = text.strip()

        return text if text else None

    @staticmethod
    def _is_not_found(result: str) -> bool:
        """Check if the Wikipedia result indicates no article was found."""
        if not result:
            return True

        not_found_patterns = [
            "No good Wikipedia Search Result was found",
            "Kein passender Wikipedia",
            "No se encontró",
            "Aucun résultat",
            "結果が見つかりません",
            "No Wikipedia page found",
        ]

        result_lower = result.lower()
        return any(
            pattern.lower() in result_lower
            for pattern in not_found_patterns
        )

    @staticmethod
    def _detect_language(text: str) -> str:
        try:
            return detect(text).upper()
        except Exception:
            return "UNKNOWN"