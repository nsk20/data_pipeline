"""
Place category definitions and query templates.
Each query will be formatted as: "{query} in {city_name}, {country_name}"
"""
# PLACE_QUERIES = [
#     # ═══════════════════════════════════════════════════════════════
#     # 1. CULTURAL & HISTORICAL HERITAGE
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Museums and Art Galleries",
#         "category_name": "Museums & Galleries",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "History Museums and Heritage Centers",
#         "category_name": "History Museums",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "Science Museums and Technology Centers",
#         "category_name": "Science Museums",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "Children's Museums and Interactive Exhibits",
#         "category_name": "Children's Museums",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "Open-Air Museums and Living History Sites",
#         "category_name": "Open-Air Museums",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "Ethnographic and Folk Museums",
#         "category_name": "Ethnographic Museums",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "Military Museums and War History Exhibits",
#         "category_name": "Military Museums",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "Maritime and Naval Museums",
#         "category_name": "Maritime Museums",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "Historical Landmarks and Monuments",
#         "category_name": "Historical Landmarks",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "UNESCO World Heritage Sites",
#         "category_name": "UNESCO Sites",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "Cultural Heritage Sites and Protected Buildings",
#         "category_name": "Heritage Buildings",
#         "category_group": "Cultural Heritage"
#     },
#     {
#         "query": "Historic Houses and Manor Houses open to public",
#         "category_name": "Historic Houses",
#         "category_group": "Cultural Heritage"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 2. CASTLES, PALACES & FORTIFICATIONS
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Castles and Castle Ruins",
#         "category_name": "Castles",
#         "category_group": "Fortifications & Palaces"
#     },
#     {
#         "query": "Palaces and Royal Residences",
#         "category_name": "Palaces",
#         "category_group": "Fortifications & Palaces"
#     },
#     {
#         "query": "Forts and Fortresses",
#         "category_name": "Forts & Fortresses",
#         "category_group": "Fortifications & Palaces"
#     },
#     {
#         "query": "Citadels and Defensive Structures",
#         "category_name": "Citadels",
#         "category_group": "Fortifications & Palaces"
#     },
#     {
#         "query": "Medieval Towers and Watchtowers",
#         "category_name": "Towers & Watchtowers",
#         "category_group": "Fortifications & Palaces"
#     },
#     {
#         "query": "Old Town Gates and City Walls",
#         "category_name": "Town Gates & Walls",
#         "category_group": "Fortifications & Palaces"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 3. PUBLIC ART & MONUMENTS
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Statues and Public Sculptures",
#         "category_name": "Statues & Sculptures",
#         "category_group": "Public Art & Monuments"
#     },
#     {
#         "query": "Street Art and Murals",
#         "category_name": "Street Art & Murals",
#         "category_group": "Public Art & Monuments"
#     },
#     {
#         "query": "Public Art Installations and Outdoor Exhibits",
#         "category_name": "Art Installations",
#         "category_group": "Public Art & Monuments"
#     },
#     {
#         "query": "Triumphal Arches and Victory Columns",
#         "category_name": "Arches & Columns",
#         "category_group": "Public Art & Monuments"
#     },
#     {
#         "query": "Famous Bridges and Historic Bridges",
#         "category_name": "Historic Bridges",
#         "category_group": "Public Art & Monuments"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 4. ARCHAEOLOGY & ANCIENT SITES
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Archaeological Sites and Ruins",
#         "category_name": "Archaeological Sites",
#         "category_group": "Archaeology & Ancient"
#     },
#     {
#         "query": "Roman Ruins and Ancient Roman Sites",
#         "category_name": "Roman Ruins",
#         "category_group": "Archaeology & Ancient"
#     },
#     {
#         "query": "Prehistoric Sites and Megalithic Structures",
#         "category_name": "Prehistoric Sites",
#         "category_group": "Archaeology & Ancient"
#     },
#     {
#         "query": "Ancient Temples and Temple Ruins",
#         "category_name": "Ancient Temples",
#         "category_group": "Archaeology & Ancient"
#     },
#     {
#         "query": "Ancient Amphitheatres and Coliseums",
#         "category_name": "Ancient Theatres",
#         "category_group": "Archaeology & Ancient"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 5. MEMORIALS & REMEMBRANCE
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "War Memorials and Military Cemeteries",
#         "category_name": "War Memorials",
#         "category_group": "Memorials & Remembrance"
#     },
#     {
#         "query": "Holocaust Memorials and Concentration Camp Sites",
#         "category_name": "Holocaust Memorials",
#         "category_group": "Memorials & Remembrance"
#     },
#     {
#         "query": "Peace Monuments and Reconciliation Sites",
#         "category_name": "Peace Monuments",
#         "category_group": "Memorials & Remembrance"
#     },
#     {
#         "query": "Famous Cemeteries and Historic Graveyards",
#         "category_name": "Historic Cemeteries",
#         "category_group": "Memorials & Remembrance"
#     },
#     {
#         "query": "National Memorials and Cenotaphs",
#         "category_name": "National Memorials",
#         "category_group": "Memorials & Remembrance"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 6. RELIGIOUS ARCHITECTURE
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Cathedrals and Basilicas",
#         "category_name": "Cathedrals & Basilicas",
#         "category_group": "Religious Architecture"
#     },
#     {
#         "query": "Historic Churches and Chapels",
#         "category_name": "Churches & Chapels",
#         "category_group": "Religious Architecture"
#     },
#     {
#         "query": "Monasteries and Abbeys",
#         "category_name": "Monasteries & Abbeys",
#         "category_group": "Religious Architecture"
#     },
#     {
#         "query": "Mosques and Islamic Architecture",
#         "category_name": "Mosques",
#         "category_group": "Religious Architecture"
#     },
#     {
#         "query": "Synagogues and Jewish Heritage Sites",
#         "category_name": "Synagogues",
#         "category_group": "Religious Architecture"
#     },
#     {
#         "query": "Buddhist Temples and Pagodas",
#         "category_name": "Buddhist Temples",
#         "category_group": "Religious Architecture"
#     },
#     {
#         "query": "Hindu Temples and Shrines",
#         "category_name": "Hindu Temples",
#         "category_group": "Religious Architecture"
#     },
#     {
#         "query": "Pilgrimage Sites and Sacred Places",
#         "category_name": "Pilgrimage Sites",
#         "category_group": "Religious Architecture"
#     },
#     {
#         "query": "Cloisters and Religious Gardens",
#         "category_name": "Cloisters",
#         "category_group": "Religious Architecture"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 7. PERFORMING ARTS & ENTERTAINMENT VENUES
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Theatres and Opera Houses",
#         "category_name": "Theatres & Opera",
#         "category_group": "Performing Arts"
#     },
#     {
#         "query": "Concert Halls and Auditoriums",
#         "category_name": "Concert Halls",
#         "category_group": "Performing Arts"
#     },
#     {
#         "query": "Historic Cinemas and Movie Palaces",
#         "category_name": "Historic Cinemas",
#         "category_group": "Performing Arts"
#     },
#     {
#         "query": "Cultural Centers and Community Arts Centers",
#         "category_name": "Cultural Centers",
#         "category_group": "Performing Arts"
#     },
#     {
#         "query": "Amphitheatres and Open-Air Stages",
#         "category_name": "Open-Air Stages",
#         "category_group": "Performing Arts"
#     },
#     {
#         "query": "Comedy Clubs and Cabaret Venues",
#         "category_name": "Comedy & Cabaret",
#         "category_group": "Performing Arts"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 8. PARKS & GARDENS
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Public Parks and City Parks",
#         "category_name": "Public Parks",
#         "category_group": "Parks & Gardens"
#     },
#     {
#         "query": "Botanical Gardens and Arboretums",
#         "category_name": "Botanical Gardens",
#         "category_group": "Parks & Gardens"
#     },
#     {
#         "query": "Historic Gardens and Palace Gardens",
#         "category_name": "Historic Gardens",
#         "category_group": "Parks & Gardens"
#     },
#     {
#         "query": "Japanese Gardens and Zen Gardens",
#         "category_name": "Japanese Gardens",
#         "category_group": "Parks & Gardens"
#     },
#     {
#         "query": "Rose Gardens and Flower Parks",
#         "category_name": "Rose & Flower Gardens",
#         "category_group": "Parks & Gardens"
#     },
#     {
#         "query": "Sculpture Gardens and Art Parks",
#         "category_name": "Sculpture Gardens",
#         "category_group": "Parks & Gardens"
#     },
#     {
#         "query": "Playgrounds and Family Recreation Areas",
#         "category_name": "Playgrounds",
#         "category_group": "Parks & Gardens"
#     },
#     {
#         "query": "Community Gardens and Urban Farms",
#         "category_name": "Community Gardens",
#         "category_group": "Parks & Gardens"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 9. NATURE & GEOGRAPHY
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Nature Reserves and Protected Areas",
#         "category_name": "Nature Reserves",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "National Parks and Nature Parks",
#         "category_name": "National Parks",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Forests and Woodland Trails",
#         "category_name": "Forests & Woodlands",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Lakes, Ponds, and Reservoirs",
#         "category_name": "Lakes & Reservoirs",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Rivers and Scenic Waterways",
#         "category_name": "Rivers & Waterways",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Waterfalls and Cascades",
#         "category_name": "Waterfalls",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Caves and Grottos",
#         "category_name": "Caves & Grottos",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Natural Rock Formations and Cliffs",
#         "category_name": "Rock Formations",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Canyons and Gorges",
#         "category_name": "Canyons & Gorges",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Mountains and Mountain Peaks",
#         "category_name": "Mountains & Peaks",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Volcanoes and Volcanic Sites",
#         "category_name": "Volcanoes",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Glaciers and Ice Fields",
#         "category_name": "Glaciers",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Beaches and Coastal Areas",
#         "category_name": "Beaches & Coast",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Islands and Archipelagos",
#         "category_name": "Islands",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Wetlands and Marshes",
#         "category_name": "Wetlands & Marshes",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Deserts and Sand Dunes",
#         "category_name": "Deserts & Dunes",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Hot Springs and Geysers",
#         "category_name": "Hot Springs & Geysers",
#         "category_group": "Nature & Geography"
#     },
#     {
#         "query": "Scenic Valleys and Meadows",
#         "category_name": "Valleys & Meadows",
#         "category_group": "Nature & Geography"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 10. VIEWPOINTS & OBSERVATION
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Panoramic Viewpoints and Observation Decks",
#         "category_name": "Viewpoints",
#         "category_group": "Viewpoints & Observation"
#     },
#     {
#         "query": "Observation Towers and Lookout Towers",
#         "category_name": "Observation Towers",
#         "category_group": "Viewpoints & Observation"
#     },
#     {
#         "query": "Lighthouses open to visitors",
#         "category_name": "Lighthouses",
#         "category_group": "Viewpoints & Observation"
#     },
#     {
#         "query": "Skywalk and Glass Platforms",
#         "category_name": "Skywalks",
#         "category_group": "Viewpoints & Observation"
#     },
#     {
#         "query": "TV Towers and Communication Towers with observation",
#         "category_name": "TV & Comm Towers",
#         "category_group": "Viewpoints & Observation"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 11. WILDLIFE & ZOOLOGICAL
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Zoos and Zoological Gardens",
#         "category_name": "Zoos",
#         "category_group": "Wildlife & Zoological"
#     },
#     {
#         "query": "Aquariums and Sea Life Centers",
#         "category_name": "Aquariums",
#         "category_group": "Wildlife & Zoological"
#     },
#     {
#         "query": "Wildlife Parks and Safari Parks",
#         "category_name": "Wildlife Parks",
#         "category_group": "Wildlife & Zoological"
#     },
#     {
#         "query": "Bird Sanctuaries and Aviaries",
#         "category_name": "Bird Sanctuaries",
#         "category_group": "Wildlife & Zoological"
#     },
#     {
#         "query": "Butterfly Houses and Insectariums",
#         "category_name": "Butterfly Houses",
#         "category_group": "Wildlife & Zoological"
#     },
#     {
#         "query": "Reptile Houses and Terrariums",
#         "category_name": "Reptile Houses",
#         "category_group": "Wildlife & Zoological"
#     },
#     {
#         "query": "Animal Rescue Centers and Sanctuaries",
#         "category_name": "Animal Sanctuaries",
#         "category_group": "Wildlife & Zoological"
#     },
#     {
#         "query": "Petting Farms and Farm Parks",
#         "category_name": "Petting Farms",
#         "category_group": "Wildlife & Zoological"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 12. WELLNESS, SPAS & THERMAL
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Thermal Baths and Hot Spring Spas",
#         "category_name": "Thermal Baths",
#         "category_group": "Wellness & Thermal"
#     },
#     {
#         "query": "Historic Spas and Wellness Areas",
#         "category_name": "Historic Spas",
#         "category_group": "Wellness & Thermal"
#     },
#     {
#         "query": "Public Swimming Pools and Lido",
#         "category_name": "Public Pools",
#         "category_group": "Wellness & Thermal"
#     },
#     {
#         "query": "Public Fountains and Historic Drinking Wells",
#         "category_name": "Fountains & Wells",
#         "category_group": "Wellness & Thermal"
#     },
#     {
#         "query": "Saunas and Bathhouses",
#         "category_name": "Saunas & Bathhouses",
#         "category_group": "Wellness & Thermal"
#     },
#     {
#         "query": "Health Resorts and Sanatoriums",
#         "category_name": "Health Resorts",
#         "category_group": "Wellness & Thermal"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 13. CIVIC, GOVERNMENTAL & KNOWLEDGE
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Historic Town Halls and Civic Buildings",
#         "category_name": "Town Halls",
#         "category_group": "Civic & Knowledge"
#     },
#     {
#         "query": "Libraries and Historic Archives",
#         "category_name": "Libraries & Archives",
#         "category_group": "Civic & Knowledge"
#     },
#     {
#         "query": "Universities and Historic Academic Buildings",
#         "category_name": "Universities",
#         "category_group": "Civic & Knowledge"
#     },
#     {
#         "query": "Courthouses and Parliament Buildings",
#         "category_name": "Government Buildings",
#         "category_group": "Civic & Knowledge"
#     },
#     {
#         "query": "Post Offices and Historic Government Offices",
#         "category_name": "Historic Offices",
#         "category_group": "Civic & Knowledge"
#     },
#     {
#         "query": "Planetariums and Observatories",
#         "category_name": "Planetariums",
#         "category_group": "Civic & Knowledge"
#     },
#     {
#         "query": "Research Centers and Science Institutes open to public",
#         "category_name": "Research Centers",
#         "category_group": "Civic & Knowledge"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 14. MARKETS, SQUARES & URBAN SPACES
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Historic Market Squares and Town Squares",
#         "category_name": "Market Squares",
#         "category_group": "Urban Spaces"
#     },
#     {
#         "query": "Famous Streets and Promenades",
#         "category_name": "Famous Streets",
#         "category_group": "Urban Spaces"
#     },
#     {
#         "query": "Pedestrian Zones and Shopping Streets",
#         "category_name": "Pedestrian Zones",
#         "category_group": "Urban Spaces"
#     },
#     {
#         "query": "Flea Markets and Antique Markets",
#         "category_name": "Flea Markets",
#         "category_group": "Urban Spaces"
#     },
#     {
#         "query": "Food Markets and Farmers Markets",
#         "category_name": "Food Markets",
#         "category_group": "Urban Spaces"
#     },
#     {
#         "query": "Covered Markets and Market Halls",
#         "category_name": "Market Halls",
#         "category_group": "Urban Spaces"
#     },
#     {
#         "query": "Historic Quarters and Old Town Districts",
#         "category_name": "Historic Quarters",
#         "category_group": "Urban Spaces"
#     },
#     {
#         "query": "Waterfront Promenades and Harbor Areas",
#         "category_name": "Waterfront Areas",
#         "category_group": "Urban Spaces"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 15. INDUSTRIAL HERITAGE & ENGINEERING
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Industrial Heritage Sites and Former Factories",
#         "category_name": "Industrial Heritage",
#         "category_group": "Industrial Heritage"
#     },
#     {
#         "query": "Mining Museums and Historic Mines",
#         "category_name": "Mining Sites",
#         "category_group": "Industrial Heritage"
#     },
#     {
#         "query": "Historic Railways and Railway Museums",
#         "category_name": "Railway Heritage",
#         "category_group": "Industrial Heritage"
#     },
#     {
#         "query": "Windmills and Watermills",
#         "category_name": "Mills",
#         "category_group": "Industrial Heritage"
#     },
#     {
#         "query": "Canals and Historic Locks",
#         "category_name": "Canals & Locks",
#         "category_group": "Industrial Heritage"
#     },
#     {
#         "query": "Aqueducts and Historic Water Systems",
#         "category_name": "Aqueducts",
#         "category_group": "Industrial Heritage"
#     },
#     {
#         "query": "Historic Dams and Hydroelectric Plants",
#         "category_name": "Dams & Hydro",
#         "category_group": "Industrial Heritage"
#     },
#     {
#         "query": "Automotive Museums and Car Factory Tours",
#         "category_name": "Automotive Heritage",
#         "category_group": "Industrial Heritage"
#     },
#     {
#         "query": "Aviation Museums and Historic Airfields",
#         "category_name": "Aviation Heritage",
#         "category_group": "Industrial Heritage"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 16. FOOD, DRINK & CULINARY
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Historic Restaurants and Traditional Inns",
#         "category_name": "Historic Restaurants",
#         "category_group": "Food & Drink"
#     },
#     {
#         "query": "Famous Cafes and Historic Coffee Houses",
#         "category_name": "Historic Cafes",
#         "category_group": "Food & Drink"
#     },
#     {
#         "query": "Breweries and Beer Gardens",
#         "category_name": "Breweries & Beer Gardens",
#         "category_group": "Food & Drink"
#     },
#     {
#         "query": "Wineries and Vineyards open to visitors",
#         "category_name": "Wineries & Vineyards",
#         "category_group": "Food & Drink"
#     },
#     {
#         "query": "Distilleries and Spirit Tasting",
#         "category_name": "Distilleries",
#         "category_group": "Food & Drink"
#     },
#     {
#         "query": "Chocolate Factories and Confectioneries",
#         "category_name": "Chocolate & Confections",
#         "category_group": "Food & Drink"
#     },
#     {
#         "query": "Food Halls and Gourmet Markets",
#         "category_name": "Food Halls",
#         "category_group": "Food & Drink"
#     },
#     {
#         "query": "Tea Houses and Traditional Tea Rooms",
#         "category_name": "Tea Houses",
#         "category_group": "Food & Drink"
#     },
#     {
#         "query": "Cheese Factories and Dairy Farms open to visitors",
#         "category_name": "Cheese & Dairy",
#         "category_group": "Food & Drink"
#     },
#     {
#         "query": "Cooking Schools and Culinary Workshops",
#         "category_name": "Cooking Schools",
#         "category_group": "Food & Drink"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 17. RECREATION & AMUSEMENT
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Amusement Parks and Theme Parks",
#         "category_name": "Theme Parks",
#         "category_group": "Recreation & Amusement"
#     },
#     {
#         "query": "Water Parks and Splash Pads",
#         "category_name": "Water Parks",
#         "category_group": "Recreation & Amusement"
#     },
#     {
#         "query": "Miniature Golf and Recreational Games",
#         "category_name": "Mini Golf",
#         "category_group": "Recreation & Amusement"
#     },
#     {
#         "query": "Escape Rooms and Puzzle Attractions",
#         "category_name": "Escape Rooms",
#         "category_group": "Recreation & Amusement"
#     },
#     {
#         "query": "Go-Kart Tracks and Racing Circuits",
#         "category_name": "Racing Circuits",
#         "category_group": "Recreation & Amusement"
#     },
#     {
#         "query": "Bowling Alleys and Arcades",
#         "category_name": "Bowling & Arcades",
#         "category_group": "Recreation & Amusement"
#     },
#     {
#         "query": "Trampoline Parks and Indoor Play Centers",
#         "category_name": "Trampoline Parks",
#         "category_group": "Recreation & Amusement"
#     },
#     {
#         "query": "Laser Tag and Paintball Arenas",
#         "category_name": "Laser Tag & Paintball",
#         "category_group": "Recreation & Amusement"
#     },
#     {
#         "query": "Ice Skating Rinks and Roller Rinks",
#         "category_name": "Skating Rinks",
#         "category_group": "Recreation & Amusement"
#     },
#     {
#         "query": "Fun Fairs and Carnival Grounds",
#         "category_name": "Fair Grounds",
#         "category_group": "Recreation & Amusement"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 18. SPORTS & OUTDOOR ACTIVITIES
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Football Stadiums and Sports Arenas",
#         "category_name": "Stadiums & Arenas",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Olympic Venues and Historic Sports Sites",
#         "category_name": "Olympic Venues",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Golf Courses",
#         "category_name": "Golf Courses",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Hiking Trails and Walking Paths",
#         "category_name": "Hiking Trails",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Cycling Routes and Bike Trails",
#         "category_name": "Cycling Trails",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Rock Climbing Areas and Climbing Gyms",
#         "category_name": "Climbing Areas",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Ski Resorts and Winter Sports Areas",
#         "category_name": "Ski Resorts",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Horse Riding and Equestrian Centers",
#         "category_name": "Equestrian Centers",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Canoe and Kayak Rental Points",
#         "category_name": "Canoeing & Kayaking",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Sailing Clubs and Boat Rental",
#         "category_name": "Sailing & Boating",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Fishing Spots and Angling Clubs",
#         "category_name": "Fishing Spots",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Diving Centers and Snorkeling Spots",
#         "category_name": "Diving Centers",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Surfing Beaches and Surf Schools",
#         "category_name": "Surfing",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Motorsport Circuits and Race Tracks",
#         "category_name": "Motorsport Circuits",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Tennis Courts and Badminton Courts",
#         "category_name": "Tennis & Racquet",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Skateboard Parks and BMX Tracks",
#         "category_name": "Skate Parks",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Adventure Parks and Rope Courses",
#         "category_name": "Adventure Parks",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Paragliding and Hang Gliding Launch Sites",
#         "category_name": "Paragliding",
#         "category_group": "Sports & Outdoor"
#     },
#     {
#         "query": "Zip Lines and Canopy Tours",
#         "category_name": "Zip Lines",
#         "category_group": "Sports & Outdoor"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 19. TRANSPORTATION & MARITIME
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Historic Train Stations and Railway Architecture",
#         "category_name": "Historic Stations",
#         "category_group": "Transportation"
#     },
#     {
#         "query": "Cable Cars, Funiculars, and Gondolas",
#         "category_name": "Cable Cars",
#         "category_group": "Transportation"
#     },
#     {
#         "query": "Historic Harbors and Port Areas",
#         "category_name": "Historic Harbors",
#         "category_group": "Transportation"
#     },
#     {
#         "query": "Ferry Terminals and River Cruise Docks",
#         "category_name": "Ferry Terminals",
#         "category_group": "Transportation"
#     },
#     {
#         "query": "Scenic Railways and Heritage Steam Trains",
#         "category_name": "Scenic Railways",
#         "category_group": "Transportation"
#     },
#     {
#         "query": "Boat Tours and River Cruises",
#         "category_name": "Boat Tours",
#         "category_group": "Transportation"
#     },
#     {
#         "query": "Airport Observation Areas and Aviation Points",
#         "category_name": "Aviation Viewing",
#         "category_group": "Transportation"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 20. ARCHITECTURE & NOTABLE BUILDINGS
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Art Nouveau and Art Deco Buildings",
#         "category_name": "Art Nouveau/Deco",
#         "category_group": "Architecture"
#     },
#     {
#         "query": "Gothic Architecture and Gothic Buildings",
#         "category_name": "Gothic Architecture",
#         "category_group": "Architecture"
#     },
#     {
#         "query": "Baroque and Rococo Buildings",
#         "category_name": "Baroque & Rococo",
#         "category_group": "Architecture"
#     },
#     {
#         "query": "Modern Architecture and Contemporary Buildings",
#         "category_name": "Modern Architecture",
#         "category_group": "Architecture"
#     },
#     {
#         "query": "Skyscrapers and Tall Buildings",
#         "category_name": "Skyscrapers",
#         "category_group": "Architecture"
#     },
#     {
#         "query": "Famous Houses and Birthplaces of Notable People",
#         "category_name": "Famous Birthplaces",
#         "category_group": "Architecture"
#     },
#     {
#         "query": "Clock Towers and Bell Towers",
#         "category_name": "Clock & Bell Towers",
#         "category_group": "Architecture"
#     },
#     {
#         "query": "Historic Inns and Heritage Hotels",
#         "category_name": "Heritage Hotels",
#         "category_group": "Architecture"
#     },
#     {
#         "query": "Traditional Houses and Vernacular Architecture",
#         "category_name": "Traditional Houses",
#         "category_group": "Architecture"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 21. SHOPPING & COMMERCE
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Shopping Malls and Department Stores",
#         "category_name": "Shopping Malls",
#         "category_group": "Shopping & Commerce"
#     },
#     {
#         "query": "Luxury Shopping Districts and Boutiques",
#         "category_name": "Luxury Shopping",
#         "category_group": "Shopping & Commerce"
#     },
#     {
#         "query": "Artisan Workshops and Craft Studios",
#         "category_name": "Artisan Workshops",
#         "category_group": "Shopping & Commerce"
#     },
#     {
#         "query": "Souvenir Shops and Local Specialty Stores",
#         "category_name": "Souvenir Shops",
#         "category_group": "Shopping & Commerce"
#     },
#     {
#         "query": "Bookshops and Antiquarian Bookstores",
#         "category_name": "Bookshops",
#         "category_group": "Shopping & Commerce"
#     },
#     {
#         "query": "Outlet Malls and Factory Stores",
#         "category_name": "Outlet Malls",
#         "category_group": "Shopping & Commerce"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 22. NIGHTLIFE & MUSIC
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Nightclubs and Dance Clubs",
#         "category_name": "Nightclubs",
#         "category_group": "Nightlife & Music"
#     },
#     {
#         "query": "Live Music Venues and Jazz Clubs",
#         "category_name": "Live Music Venues",
#         "category_group": "Nightlife & Music"
#     },
#     {
#         "query": "Rooftop Bars and Sky Lounges",
#         "category_name": "Rooftop Bars",
#         "category_group": "Nightlife & Music"
#     },
#     {
#         "query": "Wine Bars and Cocktail Bars",
#         "category_name": "Wine & Cocktail Bars",
#         "category_group": "Nightlife & Music"
#     },
#     {
#         "query": "Historic Pubs and Traditional Taverns",
#         "category_name": "Historic Pubs",
#         "category_group": "Nightlife & Music"
#     },
#     {
#         "query": "Karaoke Bars",
#         "category_name": "Karaoke Bars",
#         "category_group": "Nightlife & Music"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 23. EDUCATION & FAMILY
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Science Centers and Discovery Museums",
#         "category_name": "Science Centers",
#         "category_group": "Education & Family"
#     },
#     {
#         "query": "Toy Museums and Doll Museums",
#         "category_name": "Toy Museums",
#         "category_group": "Education & Family"
#     },
#     {
#         "query": "Model Railways and Miniature Parks",
#         "category_name": "Miniature Parks",
#         "category_group": "Education & Family"
#     },
#     {
#         "query": "Hands-on Workshops and Maker Spaces",
#         "category_name": "Maker Spaces",
#         "category_group": "Education & Family"
#     },
#     {
#         "query": "Educational Farms and Agricultural Exhibits",
#         "category_name": "Educational Farms",
#         "category_group": "Education & Family"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 24. SEASONAL & EVENT SPACES
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Christmas Market Locations and Holiday Markets",
#         "category_name": "Christmas Markets",
#         "category_group": "Seasonal & Events"
#     },
#     {
#         "query": "Festival Grounds and Event Venues",
#         "category_name": "Festival Grounds",
#         "category_group": "Seasonal & Events"
#     },
#     {
#         "query": "Convention Centers and Exhibition Halls",
#         "category_name": "Convention Centers",
#         "category_group": "Seasonal & Events"
#     },
#     {
#         "query": "Outdoor Cinema and Drive-In Theatres",
#         "category_name": "Outdoor Cinemas",
#         "category_group": "Seasonal & Events"
#     },
#     {
#         "query": "Carnival and Festival Parade Routes",
#         "category_name": "Carnival Routes",
#         "category_group": "Seasonal & Events"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 25. ACCOMMODATION & LODGING (NOTABLE)
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Historic Hotels and Grand Hotels",
#         "category_name": "Grand Hotels",
#         "category_group": "Notable Accommodation"
#     },
#     {
#         "query": "Castle Hotels and Palace Hotels",
#         "category_name": "Castle Hotels",
#         "category_group": "Notable Accommodation"
#     },
#     {
#         "query": "Boutique Hotels and Design Hotels",
#         "category_name": "Boutique Hotels",
#         "category_group": "Notable Accommodation"
#     },
#     {
#         "query": "Youth Hostels in Historic Buildings",
#         "category_name": "Historic Hostels",
#         "category_group": "Notable Accommodation"
#     },
#     {
#         "query": "Campgrounds and Glamping Sites",
#         "category_name": "Campgrounds",
#         "category_group": "Notable Accommodation"
#     },
#     {
#         "query": "Treehouses and Unique Accommodation",
#         "category_name": "Unique Stays",
#         "category_group": "Notable Accommodation"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 26. HEALTH & MEDICAL TOURISM
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Medical Spas and Wellness Clinics",
#         "category_name": "Medical Spas",
#         "category_group": "Health & Medical"
#     },
#     {
#         "query": "Rehabilitation Centers and Cure Houses",
#         "category_name": "Rehab Centers",
#         "category_group": "Health & Medical"
#     },
#     {
#         "query": "Yoga Retreats and Meditation Centers",
#         "category_name": "Yoga & Meditation",
#         "category_group": "Health & Medical"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 27. QUIRKY & UNIQUE ATTRACTIONS
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Unusual Museums and Quirky Attractions",
#         "category_name": "Quirky Museums",
#         "category_group": "Unique Attractions"
#     },
#     {
#         "query": "Haunted Places and Ghost Tour Sites",
#         "category_name": "Haunted Places",
#         "category_group": "Unique Attractions"
#     },
#     {
#         "query": "World Records and Superlative Attractions",
#         "category_name": "World Records",
#         "category_group": "Unique Attractions"
#     },
#     {
#         "query": "Underground Tours and Tunnel Systems",
#         "category_name": "Underground Tours",
#         "category_group": "Unique Attractions"
#     },
#     {
#         "query": "Labyrinth and Maze Attractions",
#         "category_name": "Mazes & Labyrinths",
#         "category_group": "Unique Attractions"
#     },
#     {
#         "query": "Filming Locations and Movie Sets",
#         "category_name": "Filming Locations",
#         "category_group": "Unique Attractions"
#     },
#     {
#         "query": "Optical Illusion Museums and Trick Art",
#         "category_name": "Illusion Museums",
#         "category_group": "Unique Attractions"
#     },
#     {
#         "query": "Wax Museums and Figure Museums",
#         "category_name": "Wax Museums",
#         "category_group": "Unique Attractions"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 28. AGRICULTURE & RURAL TOURISM
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Farms open to visitors and Agritourism",
#         "category_name": "Agritourism Farms",
#         "category_group": "Agriculture & Rural"
#     },
#     {
#         "query": "Orchards and Fruit Picking Farms",
#         "category_name": "Orchards",
#         "category_group": "Agriculture & Rural"
#     },
#     {
#         "query": "Lavender Fields and Flower Fields",
#         "category_name": "Flower Fields",
#         "category_group": "Agriculture & Rural"
#     },
#     {
#         "query": "Olive Groves and Olive Oil Producers",
#         "category_name": "Olive Groves",
#         "category_group": "Agriculture & Rural"
#     },
#     {
#         "query": "Herb Gardens and Medicinal Plant Gardens",
#         "category_name": "Herb Gardens",
#         "category_group": "Agriculture & Rural"
#     },
#     {
#         "query": "Bee Farms and Honey Producers",
#         "category_name": "Bee Farms",
#         "category_group": "Agriculture & Rural"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 29. PHOTOGRAPHY & SCENIC SPOTS
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Most Instagrammable Spots and Photo Locations",
#         "category_name": "Photo Spots",
#         "category_group": "Photography & Scenic"
#     },
#     {
#         "query": "Scenic Drives and Panoramic Roads",
#         "category_name": "Scenic Drives",
#         "category_group": "Photography & Scenic"
#     },
#     {
#         "query": "Sunrise and Sunset Viewing Points",
#         "category_name": "Sunrise/Sunset Points",
#         "category_group": "Photography & Scenic"
#     },
#     {
#         "query": "Reflection Lakes and Mirror Pools",
#         "category_name": "Reflection Lakes",
#         "category_group": "Photography & Scenic"
#     },

#     # ═══════════════════════════════════════════════════════════════
#     # 30. TOURS & EXPERIENCES
#     # ═══════════════════════════════════════════════════════════════
#     {
#         "query": "Walking Tour Starting Points and Tourist Information",
#         "category_name": "Tourist Info Centers",
#         "category_group": "Tours & Experiences"
#     },
#     {
#         "query": "Segway and E-Scooter Tour Starting Points",
#         "category_name": "Segway Tours",
#         "category_group": "Tours & Experiences"
#     },
#     {
#         "query": "Hot Air Balloon Launch Sites",
#         "category_name": "Balloon Flights",
#         "category_group": "Tours & Experiences"
#     },
#     {
#         "query": "Helicopter Tour Operators",
#         "category_name": "Helicopter Tours",
#         "category_group": "Tours & Experiences"
#     },
#     {
#         "query": "City Sightseeing Bus Stops",
#         "category_name": "Sightseeing Buses",
#         "category_group": "Tours & Experiences"
#     },
# ]


PLACE_QUERIES = [
    # 1. CULTURAL & HISTORICAL
    {
        "query": "Museums (Art, History, Science, Children, Military, Maritime, Ethnographic), Art Galleries",
        "category_name": "Museums & Galleries",
        "category_group": "Cultural Heritage"
    },
    {
        "query": "Historical Landmarks, UNESCO World Heritage Sites, Historic Houses, Monuments",
        "category_name": "Landmarks & Heritage",
        "category_group": "Cultural Heritage"
    },
    
    # 2. FORTIFICATIONS & PALACES
    {
        "query": "Castles, Palaces, Fortresses, Forts, Citadels, Medieval Towers, City Walls, Old Town Gates",
        "category_name": "Castles & Fortifications",
        "category_group": "Fortifications & Palaces"
    },

    # 3. PUBLIC ART & MONUMENTS
    {
        "query": "Statues, Street Art, Murals, Public Art Installations, Historic Bridges",
        "category_name": "Public Art",
        "category_group": "Public Art & Monuments"
    },

    # 4. ARCHAEOLOGY & ANCIENT SITES
    {
        "query": "Archaeological Sites, Ancient Ruins, Roman Ruins, Temples, Amphitheatres",
        "category_name": "Ancient Sites",
        "category_group": "Archaeology & Ancient"
    },

    # 5. MEMORIALS & REMEMBRANCE
    {
        "query": "War Memorials, Holocaust Memorials, National Memorials, Historic Cemeteries, War Graves",
        "category_name": "Memorials",
        "category_group": "Memorials & Remembrance"
    },

    # 6. RELIGIOUS ARCHITECTURE
    {
        "query": "Cathedrals, Basilicas, Churches, Chapels, Monasteries, Abbeys, Mosques, Synagogues, Temples",
        "category_name": "Religious Sites",
        "category_group": "Religious Architecture"
    },

    # 7. PERFORMING ARTS & ENTERTAINMENT
    {
        "query": "Theatres, Opera Houses, Concert Halls, Auditoriums, Cultural Centers, Cinemas",
        "category_name": "Performing Arts",
        "category_group": "Performing Arts"
    },

    # 8. PARKS & GARDENS
    {
        "query": "Public Parks, Botanical Gardens, Japanese Gardens, Sculpture Gardens",
        "category_name": "Parks & Gardens",
        "category_group": "Parks & Gardens"
    },

    # 9. NATURE: LAND & WATER
    {
        "query": "Nature Reserves, National Parks, Forests, Hiking Trails, Wildlife Reserves",
        "category_name": "Nature & Trails",
        "category_group": "Nature & Geography"
    },
    {
        "query": "Lakes, Ponds, Reservoirs, Rivers, Scenic Waterways, Waterfalls, Caves, Rock Formations, Canyons, Gorges",
        "category_name": "Natural Features",
        "category_group": "Nature & Geography"
    },
    {
        "query": "Mountains, Volcanoes, Glaciers, Beaches, Islands",
        "category_name": "Geography & Coast",
        "category_group": "Nature & Geography"
    },

    # 10. VIEWPOINTS & OBSERVATION
    {
        "query": "Panoramic Viewpoints, Observation Decks, Lighthouses, Skywalks",
        "category_name": "Viewpoints",
        "category_group": "Viewpoints & Observation"
    },

    # 11. WILDLIFE & ZOOLOGICAL
    {
        "query": "Zoos, Aquariums, Wildlife Parks, Bird Sanctuaries",
        "category_name": "Wildlife & Zoos",
        "category_group": "Wildlife & Zoological"
    },

    # 12. WELLNESS & THERMAL
    {
        "query": "Thermal Baths, Hot Springs, Spas, Public Pools, Saunas, Bathhouses, Public Fountains, Drinking Wells",
        "category_name": "Wellness & Spas",
        "category_group": "Wellness & Thermal"
    },

    # 13. CIVIC & KNOWLEDGE
    {
        "query": "Town Halls, Libraries, Archives, Universities, Government Buildings, Planetariums",
        "category_name": "Civic & Knowledge",
        "category_group": "Civic & Knowledge"
    },

    # 14. URBAN SPACES
    {
        "query": "Market Squares, Famous Streets, Pedestrian Zones, Historic Quarters",
        "category_name": "Urban Spaces",
        "category_group": "Urban Spaces"
    },

    # 15. INDUSTRIAL HERITAGE
    {
        "query": "Industrial Heritage, Mines, Railway Heritage, Windmills, Canals",
        "category_name": "Industrial & Engineering",
        "category_group": "Industrial Heritage"
    },

    # # 16. FOOD & DRINK
    # {
    #     "query": "Historic Restaurants, Famous Cafes, Breweries, Beer Gardens, Wineries",
    #     "category_name": "Culinary Heritage",
    #     "category_group": "Food & Drink"
    # },

    # 17. RECREATION & AMUSEMENT
    {
        "query": "Amusement Parks, Water Parks, Escape Rooms, Arcades, Skating Rinks",
        "category_name": "Amusement",
        "category_group": "Recreation & Amusement"
    },

    # 18. SPORTS & OUTDOOR
    {
        "query": "Stadiums, Golf Courses, Ski Resorts, Adventure Parks",
        "category_name": "Sports & Adventure",
        "category_group": "Sports & Outdoor"
    },

    # 19. TRANSPORTATION
    {
        "query": "Historic Train Stations, Cable Cars, Historic Harbors, Ferry Terminals",
        "category_name": "Transportation",
        "category_group": "Transportation"
    },

    # 20. ARCHITECTURE
    {
        "query": "Modern & Historic Architecture, Skyscrapers, Clock Towers",
        "category_name": "Notable Architecture",
        "category_group": "Architecture"
    },

    # 21. SHOPPING & COMMERCE
    {
        "query": "Shopping Malls, Luxury Districts, Artisan Workshops, Bookshops",
        "category_name": "Shopping",
        "category_group": "Shopping & Commerce"
    },

    # # 22. NIGHTLIFE
    # {
    #     "query": "Nightclubs, Live Music Venues, Rooftop Bars, Jazz Clubs",
    #     "category_name": "Nightlife",
    #     "category_group": "Nightlife & Music"
    # },

    # 23. EDUCATION & FAMILY
    {
        "query": "Science Centers, Toy Museums, Miniature Parks, Maker Spaces",
        "category_name": "Family & Education",
        "category_group": "Education & Family"
    },

    # 24. SEASONAL & EVENTS
    {
        "query": "Christmas Markets, Festival Grounds, Convention Centers",
        "category_name": "Events & Festivals",
        "category_group": "Seasonal & Events"
    },

    # 25. UNIQUE ATTRACTIONS
    {
        "query": "Quirky Museums, Haunted Places, Underground Tours, Filming Locations",
        "category_name": "Unique Attractions",
        "category_group": "Unique Attractions"
    },

    # 26. AGRICULTURE
    {
        "query": "Agritourism Farms, Orchards, Flower Fields, Olive Groves",
        "category_name": "Agritourism",
        "category_group": "Agriculture & Rural"
    },

    # 27. SCENIC SPOTS
    {
        "query": "Most Instagrammable Spots, Scenic Drives, Sunset Points",
        "category_name": "Scenic Spots",
        "category_group": "Photography & Scenic"
    }
]

def get_all_queries() -> list:
    """Return all place queries."""
    return PLACE_QUERIES


def get_query_count() -> int:
    """Return total number of queries."""
    return len(PLACE_QUERIES)


def get_queries_by_group(group_name: str) -> list:
    """Get all queries for a specific category group."""
    return [q for q in PLACE_QUERIES if q["category_group"] == group_name]


def get_queries_by_category(category_name: str) -> list:
    """Get queries matching a specific category name."""
    return [q for q in PLACE_QUERIES if q["category_name"] == category_name]


def get_all_category_groups() -> list:
    """Get list of all unique category groups."""
    return sorted(set(q["category_group"] for q in PLACE_QUERIES))


def get_all_category_names() -> list:
    """Get list of all unique category names."""
    return sorted(set(q["category_name"] for q in PLACE_QUERIES))


def format_query(query_template: str, city_name: str, country_name: str) -> str:
    """Format a query string with city and country."""
    return f"{query_template} in {city_name}, {country_name}"


# Quick stats when run directly
if __name__ == "__main__":
    print(f"Total queries: {get_query_count()}")
    print(f"\nCategory groups ({len(get_all_category_groups())}):")
    for group in get_all_category_groups():
        count = len(get_queries_by_group(group))
        print(f"  {group:35s} ({count} queries)")
    print(f"\nAll categories:")
    for cat in get_all_category_names():
        print(f"  - {cat}")