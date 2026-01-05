from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_routes_schema import (
    SearchSeaFclFreightRoutesSummary,
)


def get_route_service_key(service) -> str | None:
    key = f"{service.get('service_type')}"
    service_type = service.get('service_type')
    if service_type == ServiceType.SEA_FCL_FREIGHT.value:
        service_sort_key = key
    elif service_type == ServiceType.DOCUMENTS_AND_ADMIN.value or service_type == ServiceType.PORT_AND_TERMINAL.value:
        service_sort_key = f"{service.get('applicability')}-{key}"
    elif service_type == ServiceType.HAULAGE_FREIGHT.value:
        service_sort_key = f"{service.get('applicability')}-{key}-l{service.get('transportation_leg')}"
    else:
        service_sort_key = None

    return service_sort_key


def _service_rates_name_key(service_type, service) -> str | None:
    key = f"{service_type}"

    if service_type == ServiceType.SEA_FCL_FREIGHT.value:
        service_rates_name_key = key
    elif service_type == ServiceType.DOCUMENTS_AND_ADMIN.value or service_type == ServiceType.PORT_AND_TERMINAL.value:
        service_rates_name_key = f"{service.applicability}-{key}"
    elif service_type == ServiceType.HAULAGE_FREIGHT.value:
        service_rates_name_key = f"{service.applicability}-{key}-l{service.transportation_leg}-{service.transportation_mode}"
    else:
        service_rates_name_key = None

    return service_rates_name_key


def build_routes_and_point_services(data: dict, applied_routes_plans: dict) -> dict:
    points = data["route"]
    priority = data["priority"]
    applied_points = [p["point"] for p in applied_routes_plans.get("route", [])]
    routes = []
    point_services = []

    p3_index = next(i for i, p in enumerate(points) if p["point"] == "P3")
    p4_index = next(i for i, p in enumerate(points) if p["point"] == "P4")

    origin_leg = 1
    destination_leg = 2
    seq = 1

    # -------------------------
    # Route-level services
    # -------------------------
    for i in range(len(points) - 1):
        from_p = points[i]
        to_p = points[i + 1]
        service_sort_key = None

        transportation_leg = None

        if i < p3_index:
            service_type = "haulage_fcl_freight"
            applicability = "origin"

            if from_p.get('point') in applied_points:
                transportation_leg = origin_leg
                service_sort_key = f"{applicability}-{service_type}-l{transportation_leg}"
                origin_leg += 1

        elif i == p3_index:
            service_type = "sea_fcl_freight"
            applicability = None
            service_sort_key = service_type

        else:
            service_type = "haulage_fcl_freight"
            applicability = "destination"

            if from_p.get('point') in applied_points:
                transportation_leg = destination_leg
                service_sort_key = f"{applicability}-{service_type}-l{transportation_leg}"
                destination_leg -= 1

        routes.append({
            "sequence": seq,
            "from_point": from_p["point"],
            "to_point": to_p["point"],
            "from_location_id": from_p["location_id"],
            "to_location_id": to_p["location_id"],
            "service_type": service_type,
            "applicability": applicability,
            "transportation_leg": transportation_leg,
            "service_sort_key": service_sort_key,
            "priority": priority,
        })

        seq += 1

    # -------------------------
    # Point-level services
    # -------------------------
    for p in points:
        if p["point"] == "P3":
            point_services.extend([
                {
                    "point": "P3",
                    "location_id": p["location_id"],
                    "service_type": "document_and_admin",
                    "applicability": "origin",
                    "service_sort_key": "origin-document_and_admin",
                },
                {
                    "point": "P3",
                    "location_id": p["location_id"],
                    "service_type": "port_and_terminal",
                    "applicability": "origin",
                    "service_sort_key": "origin-port_and_terminal",
                },
            ])

        elif p["point"] == "P4":
            point_services.extend([
                {
                    "point": "P4",
                    "location_id": p["location_id"],
                    "service_type": "document_and_admin",
                    "applicability": "destination",
                    "service_sort_key": "destination-document_and_admin",
                },
                {
                    "point": "P4",
                    "location_id": p["location_id"],
                    "service_type": "port_and_terminal",
                    "applicability": "destination",
                    "service_sort_key": "destination-port_and_terminal",
                },
            ])

    return {
        "routes": routes,
        "point_services": point_services,
    }


def set_routes_response(routes, location_id_mappings):
    response = []

    paths = [route for route in routes if route.is_point_service == False]
    paths = sorted(paths, key=lambda r: r.sequence)

    point_service_routes = [route for route in routes if route.is_point_service is True]

    for route in paths:
        res = route.to_dict()
        res["service"] = route.service_type

        if route.service_type == ServiceType.SEA_FCL_FREIGHT.value:
            res["origin_services"] = []

            res["destination_services"] = []

            for ps_route in point_service_routes:
                if ps_route.applicability == ChargeCodeApplicability.ORIGIN.value and ps_route.origin_location_id == route.origin_location_id and ps_route.service_id:
                    res["origin_services"].append(ps_route.service_type)
                if ps_route.applicability == ChargeCodeApplicability.DESTINATION.value and ps_route.origin_location_id == route.destination_location_id and ps_route.service_id:
                    res["destination_services"].append(ps_route.service_type)

        res["applicability"] = route.applicability
        res["is_rate_added"] = True if route.service_id else False

        if not route.applicability or route.applicability == ChargeCodeApplicability.DESTINATION.value:
            res["destination_location"] = location_id_mappings.get(route.destination_location_id)

        if not route.applicability or route.applicability == ChargeCodeApplicability.ORIGIN.value:
            res["origin_location"] = location_id_mappings.get(route.origin_location_id)

        dto = SearchSeaFclFreightRoutesSummary(**res)
        response.append(dto)

    return response
