
import time
import requests_cache
from requests.exceptions import RequestException


# Persistent HTTP cache
session = requests_cache.CachedSession(
    "data/processed/geoguide_http_cache",
    backend="sqlite",
    expire_after=86400,
    allowable_methods=("GET", "POST")
)

session.headers.update({
    "User-Agent": "GeoGuideAI/1.0 (academic location assistant)"
})


# Available Overpass API servers
OVERPASS_URLS = [
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass-api.de/api/interpreter"
]


# Approved geographical categories
PLACE_CATEGORIES = {
    "restaurant": [("amenity", "restaurant")],
    "hospital": [("amenity", "hospital")],
    "pharmacy": [("amenity", "pharmacy")],
    "university": [("amenity", "university")],
    "fuel": [("amenity", "fuel")],
    "supermarket": [("shop", "supermarket")],
    "hotel": [("tourism", "hotel")],
    "tourist_attraction": [("tourism", "attraction")]
}


def search_nearby_places(
    latitude,
    longitude,
    category="restaurant",
    radius_m=1000,
    limit=10
):
    """
    Search for places around geographical coordinates.

    Uses OpenStreetMap data through the Overpass API.
    Automatically tries another server if one fails.
    """

    # Validate category
    if category not in PLACE_CATEGORIES:
        raise ValueError(
            f"Unsupported category: {category}. "
            f"Available categories: {list(PLACE_CATEGORIES)}"
        )

    # Validate coordinates
    if not (-90 <= latitude <= 90):
        raise ValueError("Invalid latitude.")

    if not (-180 <= longitude <= 180):
        raise ValueError("Invalid longitude.")

    # Validate search radius
    if not (100 <= radius_m <= 5000):
        raise ValueError(
            "Radius must be between 100 and 5000 metres."
        )

    # Validate result limit
    if not (1 <= limit <= 50):
        raise ValueError(
            "Limit must be between 1 and 50."
        )

    # Build Overpass query
    conditions = []

    for key, value in PLACE_CATEGORIES[category]:

        for element_type in ["node", "way", "relation"]:

            conditions.append(
                f'{element_type}(around:{radius_m},'
                f'{latitude},{longitude})'
                f'["{key}"="{value}"];'
            )

    query = f"""
    [out:json][timeout:25];
    (
        {" ".join(conditions)}
    );
    out center tags;
    """

    # Try available Overpass servers
    data = None
    last_error = None

    for index, endpoint in enumerate(OVERPASS_URLS):

        try:
            print(f"Trying Overpass server: {endpoint}")

            response = session.post(
                endpoint,
                data={"data": query},
                timeout=40
            )

            response.raise_for_status()

            data = response.json()

            print("Successfully connected to Overpass.")

            break

        except (RequestException, ValueError) as error:

            last_error = error

            print(f"Server request failed: {error}")

            if index < len(OVERPASS_URLS) - 1:
                print("Trying the next server in 5 seconds...")
                time.sleep(5)

    if data is None:
        raise RuntimeError(
            f"All Overpass servers failed. Last error: {last_error}"
        )

    # Extract geographical results
    elements = data.get("elements", [])

    places = []

    for element in elements:

        tags = element.get("tags", {})

        # Nodes have direct coordinates.
        # Ways and relations generally provide a center.
        coordinates = element.get("center", element)

        lat = coordinates.get("lat")
        lon = coordinates.get("lon")

        if lat is None or lon is None:
            continue

        # Extract address information
        address = tags.get("addr:full")

        if not address:

            address_parts = [
                tags.get("addr:housenumber"),
                tags.get("addr:street"),
                tags.get("addr:suburb"),
                tags.get("addr:city")
            ]

            address = ", ".join(
                part for part in address_parts if part
            )

        places.append({
            "id": element.get("id"),
            "name": tags.get("name", "Unnamed place"),
            "category": category,
            "latitude": lat,
            "longitude": lon,
            "address": address or "Address not available",
            "tags": tags
        })

    return places[:limit]


if __name__ == "__main__":

    # First obtain coordinates through geocoding.
    from src.tools.geocoding import geocode_place

    location = geocode_place("Makerere University")

    if location:

        results = search_nearby_places(
            latitude=location["latitude"],
            longitude=location["longitude"],
            category="restaurant",
            radius_m=1000,
            limit=10
        )

        print(f"\nRestaurants found: {len(results)}")

        for place in results:

            print("\nName:", place["name"])
            print("Address:", place["address"])

            print(
                "Coordinates:",
                place["latitude"],
                place["longitude"]
            )

    else:
        print("Could not find the specified location.")
