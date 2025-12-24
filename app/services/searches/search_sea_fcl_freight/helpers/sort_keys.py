from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightRoutesOrder


def _service_name_sort_key(service) -> str | None:
    key = f"{service.service_type}"

    if service.service_type == ServiceType.SEA_FCL_FREIGHT.value:
        service_sort_key = key
    elif service.service_type == ServiceType.DOCUMENTS_AND_ADMIN.value:
        service_sort_key = f"{service.applicability}-{key}"
    elif service.service_type == ServiceType.PORT_AND_TERMINAL.value:
        service_sort_key = f"{service.applicability}-{key}"
    elif service.service_type == ServiceType.HAULAGE_FREIGHT.value:
        service_sort_key = f"{service.applicability}-{key}-l{service.transportation_leg}"
    else:
        service_sort_key = None

    service.service_sort_key = service_sort_key

    return service_sort_key


def _service_rates_name_key(service_type, service) -> str | None:
    key = f"{service_type}"

    if service_type == ServiceType.SEA_FCL_FREIGHT.value:
        service_rates_name_key = key
    elif service_type == ServiceType.DOCUMENTS_AND_ADMIN.value:
        service_rates_name_key = f"{service.applicability}-{key}"
    elif service_type == ServiceType.PORT_AND_TERMINAL.value:
        service_rates_name_key = f"{service.applicability}-{key}"
    elif service_type == ServiceType.HAULAGE_FREIGHT.value:
        service_rates_name_key = f"{service.applicability}-{key}-l{service.transportation_leg}-{service.transportation_mode}"
    else:
        service_rates_name_key = None

    return service_rates_name_key


def _sort_services(services):
    for service in services:
        _service_name_sort_key(service)
    # keys = [str(item.value) for item in SearchSeaFclFreightRoutesOrder]
    #
    # key_order = {key: i for i, key in enumerate(keys)}
    #
    # def service_sorter(service):
    #     return key_order.get(service.service_sort_key, len(keys))
    #
    # services = sorted(services, key=service_sorter)

    return {"ordered_services": services}


from typing import List, Dict


def build_services_for_route(route_points: List[Dict]) -> List[Dict]:
    """
    Convert a linear route into a structured array of service objects
    with associated point ranges and sequence.
    """
    points = {p["point"]: p["location_id"] for p in route_points}
    services: List[Dict] = []
    seq = 1  # initialize sequence

    # --- ORIGIN SIDE ---
    origin_main_port = points.get("P3")
    origin_location = points.get("P1")
    origin_leg1 = points.get("P2")

    # Haulage L1: P1 -> P3
    if origin_location:
        services.append({
            "service_sort_key": f"{ChargeCodeApplicability.ORIGIN.value}-{ServiceType.HAULAGE_FREIGHT.value}-l1",
            "from_point": origin_location,
            "to_point": origin_main_port,
            "service_type": ServiceType.HAULAGE_FREIGHT.value,
            "sequence": seq
        })
        seq += 1

    # Haulage L2: P2 -> P3
    if origin_leg1:
        services.append({
            "service_sort_key": f"{ChargeCodeApplicability.ORIGIN.value}-{ServiceType.HAULAGE_FREIGHT.value}-l2",
            "from_point": origin_leg1,
            "to_point": origin_main_port,
            "service_type": ServiceType.HAULAGE_FREIGHT.value,
            "sequence": seq
        })
        seq += 1

    # Port and document are always tied to main port
    if origin_main_port:
        services.append({
            "service": f"{ChargeCodeApplicability.ORIGIN}-{ServiceType.DOCUMENTS_AND_ADMIN.value}",
            "from_point": origin_main_port,
            "to_point": origin_main_port,
            "service_type": ServiceType.DOCUMENTS_AND_ADMIN.value,
            "sequence": seq
        })
        services.append({
            "service_sort_key": f"{ChargeCodeApplicability.ORIGIN.value}-{ServiceType.PORT_AND_TERMINAL.value}",
            "service_type": ServiceType.PORT_AND_TERMINAL.value,
            "from_point": origin_main_port,
            "to_point": origin_main_port,
            "sequence": seq
        })
        seq += 1

    # --- DESTINATION SIDE ---
    dest_main_port = points.get("P4")
    dest_leg1 = points.get("P5")
    dest_location = points.get("P6")

    # Haulage L1: P6 -> P4
    if dest_location:
        services.append({
            "service_sort_key": f"{ChargeCodeApplicability.DESTINATION.value}-{ServiceType.HAULAGE_FREIGHT.value}-l1",
            "service_type": ServiceType.HAULAGE_FREIGHT.value,
            "from_point": dest_location,
            "to_point": dest_main_port,
            "sequence": seq
        })
        seq += 1

    if dest_leg1:
        services.append({
            "service_sort_key": f"{ChargeCodeApplicability.DESTINATION.value}-{ServiceType.HAULAGE_FREIGHT.value}-l2",
            "service_type": ServiceType.HAULAGE_FREIGHT.value,
            "from_point": dest_leg1,
            "to_point": dest_main_port,
            "sequence": seq
        })
        seq += 1

    if dest_main_port:
        services.append({
            "service_sort_key": f"{ChargeCodeApplicability.DESTINATION.value}-{ServiceType.DOCUMENTS_AND_ADMIN.value}",
            "service_type": ServiceType.DOCUMENTS_AND_ADMIN.value,
            "from_point": dest_main_port,
            "to_point": dest_main_port,
            "sequence": seq
        })
        services.append({
            "service_sort_key": f"{ChargeCodeApplicability.DESTINATION.value}-{ServiceType.PORT_AND_TERMINAL.value}",
            "service_type": ServiceType.PORT_AND_TERMINAL.value,
            "from_point": dest_main_port,
            "to_point": dest_main_port,
            "sequence": seq
        })
        seq += 1

    # --- SEA FREIGHT ---
    if origin_main_port and dest_main_port:
        services.append({
            "service_sort_key": ServiceType.SEA_FCL_FREIGHT.value,
            "service_type": ServiceType.SEA_FCL_FREIGHT.value,
            "from_point": origin_main_port,
            "to_point": dest_main_port,
            "sequence": seq
        })
        seq += 1

    return services
