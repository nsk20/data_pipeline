#!/usr/bin/env python3
"""
City Places Data Pipeline
=========================

Discovers popular places in cities worldwide using Google Places API
and enriches them with Wikipedia descriptions.

Usage:
    # Run pipeline and store in DB
    python main.py run --country Germany
    python main.py run --country Germany --city Berlin
    python main.py run --country Japan --city Tokyo --groups "Cultural Heritage"

    # Run pipeline and also export CSV
    python main.py run --country Germany --city Berlin --export-csv

    # Export existing DB data to CSV
    python main.py export --country Germany
    python main.py export --country Germany --city Berlin --output ./berlin_places.csv
    python main.py export --country Germany --split-by-city

    # Export summary report
    python main.py export-summary --country Germany

    # Other commands
    python main.py list-categories
    python main.py list-countries
    python main.py stats

Set your Google Places API key:
    export GOOGLE_PLACES_API_KEY="your-key-here"
"""

from cli import main

if __name__ == '__main__':
    main()