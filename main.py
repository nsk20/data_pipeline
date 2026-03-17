#!/usr/bin/env python3
"""
City Places Data Pipeline
=========================

Discovers popular places in cities worldwide using Google Places API
and enriches them with Wikipedia descriptions.

Usage:
    python main.py run --country Germany
    python main.py run --country Germany --city Berlin
    python main.py run --country Japan --city Tokyo --groups "Cultural Heritage"
    python main.py list-categories
    python main.py stats
    
Set your Google Places API key:
    export GOOGLE_PLACES_API_KEY="your-key-here"
"""

from cli import main

if __name__ == '__main__':
    main()