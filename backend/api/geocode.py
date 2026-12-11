import requests
from django.conf import settings

FALLBACK = [
    ("Seattle, Washington", -122.3321, 47.6062),
    ("Portland, Oregon", -122.6765, 45.5231),
    ("Denver, Colorado", -104.9903, 39.7392),
    ("Chicago, Illinois", -87.6298, 41.8781),
    ("Dallas, Texas", -96.7970, 32.7767),
    ("New York, New York", -74.0060, 40.7128),
]


def search(query: str) -> list[dict]:
    if settings.MAPBOX_TOKEN:
        r = requests.get(
            f"https://api.mapbox.com/geocoding/v5/mapbox.places/{query}.json",
            params={
                "access_token": settings.MAPBOX_TOKEN,
                "country": "US",
                "types": "place,address",
                "limit": 6,
            },
            timeout=(3, 10),
        )
        r.raise_for_status()
        return [
            {
                "label": f["place_name"],
                "longitude": f["center"][0],
                "latitude": f["center"][1],
            }
            for f in r.json().get("features", [])
        ]
    q = query.lower()
    return [
        {"label": n, "longitude": x, "latitude": y}
        for n, x, y in FALLBACK
        if q in n.lower()
    ][:6]
