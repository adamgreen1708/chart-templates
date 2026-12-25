# Hand-set long film title breaks to avoid orphan words or numbers.
# Keep film title and year together in one horizontal label.
CHART_CONFIG = {
    "chart_type": "career_transfer_map",
    "layout_variant": "gallery_composed",
    "data_format": "long",
    "bond_station_file": "archive/projects/2026-12-hollywood-underground/data/official_bond_stations.csv",
    "data_file": "archive/projects/2026-12-hollywood-underground/data/shared_film_stations.csv",
    "layout_file": "archive/projects/2026-12-hollywood-underground/data/network_layout.json",
    "output_file": "archive/projects/2026-12-hollywood-underground/output/bond_underground_gallery_composed.png",
    "title": "The Bond Underground",
    "subtitle": "18 Bond cast members • 54 shared films • 147 co-credits",
    "bond_actor_order": ["Sean Connery", "George Lazenby", "Roger Moore", "Timothy Dalton", "Pierce Brosnan", "Daniel Craig"],
    "bond_actor_order_source": "https://www.007.com/007-first-and-last",
    "gallery_outer_margin": 250,
    "gallery_paper_aspect": 841 / 594,
    "gallery_bottom_extra": 67,
    "render_profile": "standard",
    "dpi": 240,
    "source_text": "Wikidata + corroborating cast listings; provisional career coverage.",
}
