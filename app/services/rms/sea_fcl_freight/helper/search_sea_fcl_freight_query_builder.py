# rms/shape_sql.py

def shape_clause(side, shape):
    if shape == "PINCODE":
        return f"{side}_leg1_location_id IS NOT NULL"

    if shape == "ICD":
        return (
            f"{side}_leg1_location_id IS NULL AND "
            f"{side}_location_id <> {side}_main_port_id"
        )

    return (
        f"{side}_leg1_location_id IS NULL AND "
        f"{side}_location_id = {side}_main_port_id"
    )
# rms/query_builder.py


def build_where(plan):
    clauses = []
    params = {}

    for side in ("origin", "destination"):
        s = plan[side]

        clauses += [
            f"{side}_location_id = :{side}_location_id",
            f"{side}_main_port_id = :{side}_main_port_id",
            shape_clause(side, s["shape"]),
        ]

        params[f"{side}_location_id"] = s["location_id"]
        params[f"{side}_main_port_id"] = s["main_port_id"]

        if s["leg1_location_id"] is None:
            clauses.append(f"{side}_leg1_location_id IS NULL")
        else:
            clauses.append(f"{side}_leg1_location_id = :{side}_leg1_location_id")
            params[f"{side}_leg1_location_id"] = s["leg1_location_id"]

    return clauses, params




