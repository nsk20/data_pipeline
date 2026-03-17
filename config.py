"""
Configuration settings for the City Places Data Pipeline.
"""
import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PipelineConfig:
    """Central configuration for the pipeline."""

    # API Keys
    google_api_key: str = field(
        default_factory=lambda: os.getenv("GOOGLE_PLACES_API_KEY", "")
    )

    # File paths
    cities_csv_path: str = "cities.csv"
    database_path: str = "city_places.db"

    # ── Output directories ────────────────────────────────────────
    output_base_dir: str = "output"        # Root for all file output
    csv_dir: str = "csv"                    # Sub-folder under output_base_dir
    markdown_dir: str = "markdown"          # Sub-folder under output_base_dir
    export_dir: str = "exports"             # For standalone bulk exports

    # Google Places API settings
    google_places_page_size: int = 20
    google_places_max_results_per_query: int = 60
    google_places_page_delay: float = 2.0
    google_places_query_delay: float = 1.0
    google_places_city_delay: float = 2.0

    # Wikipedia settings
    wiki_max_content_chars: int = 10000
    wiki_top_k_results: int = 1
    wiki_delay: float = 1.0

    # Pipeline settings
    batch_size: int = 10
    max_retries: int = 3
    retry_delay: float = 5.0

    # File writing
    write_csv: bool = True
    write_markdown: bool = True

    # Logging
    log_level: str = "INFO"
    log_file: str = "pipeline.log"

    # Language mapping
    country_language_map: dict = field(default_factory=lambda: {
        "Germany": ["de"],
        "France": ["fr"],
        "Spain": ["es"],
        "Italy": ["it"],
        "Portugal": ["pt"],
        "Netherlands": ["nl"],
        "Belgium": ["nl", "fr"],
        "Austria": ["de"],
        "Switzerland": ["de", "fr", "it"],
        "Brazil": ["pt"],
        "Mexico": ["es"],
        "Japan": ["ja"],
        "China": ["zh"],
        "South Korea": ["ko"],
        "Russia": ["ru"],
        "Turkey": ["tr"],
        "Poland": ["pl"],
        "Czech Republic": ["cs"],
        "Sweden": ["sv"],
        "Norway": ["no"],
        "Denmark": ["da"],
        "Finland": ["fi"],
        "Greece": ["el"],
        "Romania": ["ro"],
        "Hungary": ["hu"],
        "Thailand": ["th"],
        "Vietnam": ["vi"],
        "Indonesia": ["id"],
        "India": ["hi"],
        "Saudi Arabia": ["ar"],
        "Egypt": ["ar"],
        "United Arab Emirates": ["ar"],
        "Israel": ["he"],
        "Ukraine": ["uk"],
        "Croatia": ["hr"],
        "Serbia": ["sr"],
        "Bulgaria": ["bg"],
        "Argentina": ["es"],
        "Colombia": ["es"],
        "Chile": ["es"],
        "Peru": ["es"],
        "Venezuela": ["es"],
        "Malaysia": ["ms"],
        "Philippines": ["tl"],
        "Taiwan": ["zh"],
        "Iran": ["fa"],
        "Iraq": ["ar"],
    })

    def get_fallback_languages(self, country_name: str) -> list:
        return self.country_language_map.get(country_name, [])

    @property
    def csv_base_path(self) -> str:
        return os.path.join(self.output_base_dir, self.csv_dir)

    @property
    def markdown_base_path(self) -> str:
        return os.path.join(self.output_base_dir, self.markdown_dir)

    def validate(self):
        errors = []
        if not self.google_api_key:
            errors.append(
                "GOOGLE_PLACES_API_KEY is not set. "
                "Set it as an environment variable."
            )
        if not os.path.exists(self.cities_csv_path):
            errors.append(f"Cities CSV file not found: {self.cities_csv_path}")
        if errors:
            raise ValueError(
                "Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors)
            )