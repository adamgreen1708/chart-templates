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
    "gallery_route_palette": {
        "SC": "#111111", "GL": "#111111", "RM": "#111111",
        "TD": "#111111", "PB": "#111111", "DC": "#111111",
        "BL": "#AF6684", "LM": "#34536B", "DL": "#6F7D3A",
        "CL": "#87354B", "SB": "#436B93", "RC": "#B77253",
        "JD": "#713F68", "EG": "#2C7F7B", "MM": "#987321",
        "RF": "#285E50", "BW": "#8875AB", "CW": "#A84C36",
    },
    "gallery_outer_margin": 250,
    "gallery_paper_aspect": 841 / 594,
    "gallery_bottom_extra": 67,
    "render_profile": "standard",
    "dpi": 240,
    "source_text": "Wikidata + corroborating cast listings; provisional career coverage.",
}
