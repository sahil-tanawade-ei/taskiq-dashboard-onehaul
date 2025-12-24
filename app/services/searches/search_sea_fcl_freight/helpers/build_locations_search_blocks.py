from typing import TypedDict, Optional


class RouteSide(TypedDict):
    location_id: Optional[int]
    leg1_location_id: Optional[int]
    main_port_id: int


class RoutePlan(TypedDict):
    origin: RouteSide
    destination: RouteSide


class SearchPlan(TypedDict):
    origin: RouteSide
    destination: RouteSide
    priority: int


def resolve_side(
        *,
        location_id: int | None,
        leg1_location_id: int | None,
        main_port_id: int,
) -> RouteSide:
    if location_id == main_port_id:
        location_id = None

    return {
        "location_id": location_id,
        "leg1_location_id": leg1_location_id,
        "main_port_id": main_port_id,
    }


def build_route(payload) -> RoutePlan:
    if not payload.origin_main_port_id or not payload.destination_main_port_id:
        raise ValueError("Origin and destination main ports are mandatory")

    return {
        "origin": resolve_side(
            location_id=payload.origin_location_id,
            leg1_location_id=payload.origin_leg1_location_id,
            main_port_id=payload.origin_main_port_id,
        ),
        "destination": resolve_side(
            location_id=payload.destination_location_id,
            leg1_location_id=payload.destination_leg1_location_id,
            main_port_id=payload.destination_main_port_id,
        ),
    }
