from typing import TypedDict, List, Optional


class LinearPoint(TypedDict):
    point: str
    location_id: int


def build_search_plans(route: dict) -> List[LinearPoint]:
    origin = route["origin"]
    destination = route["destination"]

    if not origin.get("main_port_id") or not destination.get("main_port_id"):
        raise ValueError("Both origin and destination main_port_id are required")

    linear_route: List[LinearPoint] = []

    # -------- ORIGIN SIDE --------
    if origin.get("location_id"):
        linear_route.append({
            "point": "P1",
            "location_id": origin["location_id"],
        })

    if origin.get("leg1_location_id"):
        linear_route.append({
            "point": "P2",
            "location_id": origin["leg1_location_id"],
        })

    # -------- MANDATORY PORTS --------
    linear_route.append({
        "point": "P3",
        "location_id": origin["main_port_id"],
    })

    linear_route.append({
        "point": "P4",
        "location_id": destination["main_port_id"],
    })

    # -------- DESTINATION SIDE --------
    if destination.get("leg1_location_id"):
        linear_route.append({
            "point": "P5",
            "location_id": destination["leg1_location_id"],
        })

    if destination.get("location_id"):
        linear_route.append({
            "point": "P6",
            "location_id": destination["location_id"],
        })

    return linear_route


from typing import List, TypedDict


class LinearPoint(TypedDict):
    point: str
    location_id: int


class SearchPlan(TypedDict):
    route: List[LinearPoint]
    priority: int


def build_all_subroutes(
        linear_route: List[LinearPoint],
) -> List[SearchPlan]:
    # Find mandatory anchors
    p3_index = next(i for i, p in enumerate(linear_route) if p["point"] == "P3")
    p4_index = next(i for i, p in enumerate(linear_route) if p["point"] == "P4")

    if p4_index <= p3_index:
        raise ValueError("Invalid route ordering: P4 must be after P3")

    subroutes: List[List[LinearPoint]] = []

    # Left expansion: P3, P2, P1 (if present)
    left_indices = list(range(0, p3_index + 1))

    # Right expansion: P4, P5, P6
    right_indices = list(range(p4_index, len(linear_route)))

    for left_start in reversed(left_indices):
        for right_end in range(p4_index + 1, len(linear_route) + 1):
            candidate = linear_route[left_start:right_end]

            # Ensure P3 & P4 are inside
            points = {p["point"] for p in candidate}
            if "P3" in points and "P4" in points:
                subroutes.append(candidate)

    # Remove duplicates
    unique_routes = []
    seen = set()
    for r in subroutes:
        key = tuple(p["point"] for p in r)
        if key not in seen:
            seen.add(key)
            unique_routes.append(r)

    # Priority: longest first
    unique_routes.sort(key=len, reverse=True)

    return [
        {"route": route, "priority": idx + 1}
        for idx, route in enumerate(unique_routes)
    ]


def route_to_raw_locations(route: list[dict]) -> dict:
    points = {p["point"]: p["location_id"] for p in route}

    origin_main_port_id = points["P3"]
    destination_main_port_id = points["P4"]

    origin_location_id = points.get("P1")
    origin_leg1_location_id = points.get("P2")

    destination_location_id = points.get("P6")
    destination_leg1_location_id = points.get("P5")

    # ---- ORIGIN LOGIC ----
    if origin_location_id is None:
        if origin_leg1_location_id is not None:
            # P2 exists, P1 missing → promote to P3
            origin_location_id = origin_main_port_id
            origin_leg1_location_id = None
        else:
            # Only P3 exists
            origin_location_id = origin_main_port_id
            origin_leg1_location_id = None

    # ---- DESTINATION LOGIC ----
    if destination_location_id is None:
        if destination_leg1_location_id is not None:
            # P5 exists, P6 missing → promote to P4
            destination_location_id = destination_main_port_id
            destination_leg1_location_id = None
        else:
            # Only P4 exists
            destination_location_id = destination_main_port_id
            destination_leg1_location_id = None

    return {
        "origin": {
            "location_id": origin_location_id,
            "leg1_location_id": origin_leg1_location_id,
            "main_port_id": origin_main_port_id,
        },
        "destination": {
            "location_id": destination_location_id,
            "leg1_location_id": destination_leg1_location_id,
            "main_port_id": destination_main_port_id,
        },
    }
