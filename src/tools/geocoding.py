
import requests_cache
from requests.exceptions import RequestException


# Persistent HTTP cache: successful results can be reused.
session = requests_cache.CachedSession(
    "data/processed/geoguide_http_cache",
    backend="sqlite",
    expire_after=86400
)

session.headers.update({
    "User-Agent": "GeoGuideAI/1.0 (academic location assistant)"
})

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"


def geocode_place(place_name, country="Uganda"):
    """
    Convert a place name into geographical coordinates.

    Returns the best matching result or None.
    """

    if not place_name or not place_name.strip():
        raise ValueError("Place name cannot be empty.")

    params = {
        "q": f"{place_name}, {country}",
        "format": "jsonv2",
        "limit": 5,
        "addressdetails": 1
    }

    try:
        response = session.get(
            NOMINATIM_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        results = response.json()

        if not results:
            return None

        result = results[0]

        return {
            "name": result.get("name"),
            "display_name": result.get("display_name"),
            "latitude": float(result["lat"]),
            "longitude": float(result["lon"]),
            "category": result.get("category"),
            "type": result.get("type"),
            "address": result.get("address", {})
        }

    except RequestException as error:
        raise RuntimeError(
            f"Geocoding service error: {error}"
        ) from error


if __name__ == "__main__":

    result = geocode_place("Makerere University")

    if result:
        print("Place:", result["display_name"])
        print("Latitude:", result["latitude"])
        print("Longitude:", result["longitude"])
    else:
        print("Location not found.")
