CHART_CONFIG = {
    "data_file": "archive/projects/2026-12-bond-underground/data/film_credits.csv",
    "data_format": "long",
    "chart_type": "relationship_tube",
    "render_profile": "social_square",
    "title": "The Bond Underground",
    "subtitle": "Nine actors. Ten films. Connections beyond 007.",
    "explainer": "Selected credits in release order. Distance is schematic.",
    "output_file": "output/bond_underground.png",
    "dpi": 200,
    "source_text": "Sources: 007, AFI, studios, British Council",
    "route_field": "actor",
    "station_field": "film_id",
    "interchange_caption": "Shared station = credited in the same film.",
    "route_colors": {
        "Pierce Brosnan": "#0072B2",
        "Judi Dench": "#D55E00",
        "Robbie Coltrane": "#00855E",
        "Christopher Lee": "#36454F",
        "Eva Green": "#8954A1",
        "Daniel Craig": "#41AAC7",
        "Ralph Fiennes": "#C43D66",
        "Mads Mikkelsen": "#9C7800",
        "Christoph Waltz": "#704C30"
    },
    "station_layout": {
        "goldeneye": {
            "xy": [
                2,
                8
            ],
            "label": "GoldenEye",
            "offset": [
                -2,
                16
            ],
            "ha": "right",
            "va": "bottom"
        },
        "world": {
            "xy": [
                2,
                5
            ],
            "label": "The World Is\nNot Enough",
            "offset": [
                -14,
                0
            ],
            "ha": "right",
            "va": "center"
        },
        "goblet": {
            "xy": [
                5,
                2
            ],
            "label": "Harry Potter:\nGoblet of Fire",
            "offset": [
                -13,
                -10
            ],
            "ha": "right",
            "va": "top"
        },
        "casino": {
            "xy": [
                5,
                5
            ],
            "label": "Casino\nRoyale",
            "offset": [
                -15,
                14
            ],
            "ha": "right",
            "va": "bottom"
        },
        "compass": {
            "xy": [
                5,
                8
            ],
            "label": "The Golden\nCompass",
            "offset": [
                0,
                16
            ],
            "ha": "center",
            "va": "bottom"
        },
        "gun": {
            "xy": [
                8,
                8
            ],
            "label": "The Man with\nthe Golden Gun",
            "offset": [
                14,
                0
            ],
            "ha": "left",
            "va": "center"
        },
        "clash": {
            "xy": [
                8,
                2
            ],
            "label": "Clash of\nthe Titans",
            "offset": [
                0,
                -16
            ],
            "ha": "center",
            "va": "top"
        },
        "skyfall": {
            "xy": [
                8,
                5
            ],
            "label": "Skyfall",
            "offset": [
                13,
                14
            ],
            "ha": "left",
            "va": "bottom"
        },
        "musketeers": {
            "xy": [
                11,
                2
            ],
            "label": "The Three\nMusketeers",
            "offset": [
                12,
                -2
            ],
            "ha": "left",
            "va": "center"
        },
        "spectre": {
            "xy": [
                11,
                5
            ],
            "label": "Spectre",
            "offset": [
                12,
                0
            ],
            "ha": "left",
            "va": "center"
        }
    }
}
