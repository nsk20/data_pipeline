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
    google_api_key: str = field(default_factory=lambda: os.getenv("GOOGLE_PLACES_API_KEY", ""))
    
    # File paths
    cities_csv_path: str = "cities.csv"
    database_path: str = "city_places.db"
    
    # Google Places API settings
    google_places_page_size: int = 20
    google_places_max_results_per_query: int = 60  # API limit is 60
    google_places_page_delay: float = 2.0  # seconds between page requests
    google_places_query_delay: float = 1.0  # seconds between different queries
    google_places_city_delay: float = 2.0  # seconds between cities
    
    # Wikipedia settings
    wiki_max_content_chars: int = 10000
    wiki_top_k_results: int = 1
    wiki_delay: float = 1.0  # seconds between Wikipedia requests
    
    # Pipeline settings
    batch_size: int = 10  # Number of cities to process before committing
    max_retries: int = 3
    retry_delay: float = 5.0
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "pipeline.log"
    
    # Language mapping: country_name -> list of Wikipedia language codes to try
    # English is always tried first; these are fallbacks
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
        """Get fallback Wikipedia languages for a country."""
        return self.country_language_map.get(country_name, [])
    
    def validate(self):
        """Validate configuration."""
        errors = []
        if not self.google_api_key:
            errors.append("GOOGLE_PLACES_API_KEY is not set. Set it as an environment variable.")
        if not os.path.exists(self.cities_csv_path):
            errors.append(f"Cities CSV file not found: {self.cities_csv_path}")
        if errors:
            raise ValueError("Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors))