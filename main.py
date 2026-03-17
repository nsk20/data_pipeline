#!/usr/bin/env python3
"""
City Places Data Pipeline
=========================

Discovers popular places in cities worldwide using Google Places API
and enriches them with Wikipedia descriptions.

All outputs (DB, CSV, Markdown) are written IN PARALLEL as data arrives.

Output structure:
    output/
    ├── csv/
    │   └── Germany/
    │       └── North_Rhine-Westphalia/
    │           ├── Aachen.csv
    │           └── Cologne.csv
    └── markdown/
        └── Germany/
            └── North_Rhine-Westphalia/
                ├── Aachen.md
                └── Cologne.md

Usage:
    python main.py run --country Germany
    python main.py run --country Germany --city Berlin
    python main.py run --country Germany --no-csv --no-md   # DB only
    python main.py export --country Germany --hierarchical
    python main.py enrich-wiki --country Germany
    python main.py stats
    python main.py list-categories

Set your Google Places API key:
    export GOOGLE_PLACES_API_KEY="your-key-here"
"""

from cli import main

if __name__ == "__main__":
    main()