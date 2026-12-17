
import requests_cache
from requests.exceptions import RequestException

from src.tools.geocoding import geocode_place


# OSRM public routing service
OSRM_BASE_URL = "https://router.project-osrm.org"

# Persistent HTTP cache
session = requests_cache.CachedSession(
    "data/processed/geoguide_http_cache",
    backend="sqlite",
    expire_after=86400
)

session.headers.update({
    "User-Agent": "GeoGuideAI/1.0 (academic location assistant)"
})


def build_instruction(step):
    """
    Convert OSRM maneuver information into readable directions.
    """

    maneuver = step.get("maneuver", {})

    maneuver_type = maneuver.get("type", "")
    modifier = maneuver.get("modifier", "")
    road_name = step.get("name", "")

    if maneuver_type == "depart":
        instruction = "Start your journey"

    elif maneuver_type == "arrive":
        instruction = "You have arrived at your destination"

    elif maneuver_type == "turn":
        instruction = f"Turn {modifier}"

    elif maneuver_type == "roundabout":
        exit_number = maneuver.get("exit")

        if exit_number:
            instruction = (
                f"At the roundabout, take exit {exit_number}"
            )
        else:
            instruction = "Enter the roundabout"

    elif maneuver_type == "fork":
        instruction = f"At the fork, keep {modifier}"

    elif maneuver_type == "merge":
        instruction = "Merge"

    elif maneuver_type == "on ramp":
        instruction = "Take the entrance ramp"

    elif maneuver_type == "off ramp":
        instruction = "Take the exit ramp"

    elif maneuver_type == "end of road":
        instruction = f"At the end of the road, turn {modifier}"

    elif maneuver_type == "continue":
        instruction = "Continue"

    else:
        instruction = maneuver_type.replace("_", " ").capitalize()

    if road_name and maneuver_type not in ["arrive"]:
        instruction += f" onto {road_name}"

    return instruction


def get_route(origin, destination, country="Uganda"):
    """
    Calculate a driving route between two named places.

    Returns distance, estimated duration, route geometry
    and turn-by-turn instructions.
    """

    if not origin or not origin.strip():
        raise ValueError("Origin cannot be empty.")

    if not destination or not destination.strip():
        raise ValueError("Destination cannot be empty.")

    # Convert origin and destination into coordinates.
    start = geocode_place(origin, country)
    end = geocode_place(destination, country)

    if not start:
        raise ValueError(f"Could not locate origin: {origin}")

    if not end:
        raise ValueError(
            f"Could not locate destination: {destination}"
        )

    # OSRM expects longitude first, then latitude.
    start_coordinates = (
        f"{start['longitude']},{start['latitude']}"
    )

    end_coordinates = (
        f"{end['longitude']},{end['latitude']}"
    )

    coordinates = (
        f"{start_coordinates};{end_coordinates}"
    )

    route_url = (
        f"{OSRM_BASE_URL}/route/v1/driving/{coordinates}"
    )

    params = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "true"
    }

    try:
        response = session.get(
            route_url,
            params=params,
            timeout=40
        )

        response.raise_for_status()

        data = response.json()

    except RequestException as error:
        raise RuntimeError(
            f"Routing service request failed: {error}"
        ) from error

    except ValueError as error:
        raise RuntimeError(
            "Routing service returned invalid JSON."
        ) from error

    # Check OSRM response status.
    if data.get("code") != "Ok":

        raise RuntimeError(
            f"Could not calculate route: "
            f"{data.get('message', data.get('code'))}"
        )

    routes = data.get("routes", [])

    if not routes:
        raise RuntimeError("No route was found.")

    route = routes[0]

    # Extract route summary.
    distance_m = route["distance"]
    duration_s = route["duration"]

    distance_km = distance_m / 1000
    duration_minutes = duration_s / 60

    # Extract turn-by-turn instructions.
    instructions = []

    for leg in route.get("legs", []):

        for step in leg.get("steps", []):

            maneuver = step.get("maneuver", {})

            instructions.append({
                "instruction": build_instruction(step),
                "distance_m": round(step.get("distance", 0), 2),
                "duration_s": round(step.get("duration", 0), 2),
                "road": step.get("name", ""),
                "maneuver_type": maneuver.get("type"),
                "modifier": maneuver.get("modifier")
            })

    # Return structured route information.
    return {
        "origin": start["display_name"],
        "destination": end["display_name"],
        "distance_km": round(distance_km, 2),
        "duration_minutes": round(duration_minutes, 2),
        "distance_meters": round(distance_m, 2),
        "duration_seconds": round(duration_s, 2),
        "instructions": instructions,
        "geometry": route.get("geometry"),
        "start_coordinates": {
            "latitude": start["latitude"],
            "longitude": start["longitude"]
        },
        "destination_coordinates": {
            "latitude": end["latitude"],
            "longitude": end["longitude"]
        },
        "snapped_waypoints": data.get("waypoints", [])
    }


if __name__ == "__main__":

    origin = "Makerere University"
    destination = "Mulago Hospital"

    print("\nCalculating route...")

    try:

        result = get_route(origin, destination)

        print("\n========== ROUTE SUMMARY ==========")

        print("Origin:", result["origin"])
        print("Destination:", result["destination"])

        print(
            "Distance:",
            result["distance_km"],
            "km"
        )

        print(
            "Estimated duration:",
            result["duration_minutes"],
            "minutes"
        )

        print("\n========== DIRECTIONS ==========")

        for index, step in enumerate(
            result["instructions"],
            start=1
        ):

            print(f"\n{index}. {step['instruction']}")

            print(
                "   Distance:",
                round(step["distance_m"], 1),
                "metres"
            )

        print("\nRoute calculation successful.")

    except (ValueError, RuntimeError) as error:

        print("\nRoute calculation failed:", error)
