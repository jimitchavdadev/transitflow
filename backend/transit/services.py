import pandas as pd
from transit.models import TransitRoute, VehicleTelemetry


def compute_route_comparison() -> list[dict]:
    routes = list(TransitRoute.objects.all().values())
    telemetry = list(VehicleTelemetry.objects.all().values())
    if not routes:
        return []
    df_tel = pd.DataFrame(telemetry)
    results = []
    for r in routes:
        if df_tel.empty:
            results.append({
                "route_code": r["code"],
                "route_name": r["name"],
                "corridor": r["corridor"],
                "on_time_pct": 100.0,
                "avg_load_pct": 0.0,
                "avg_delay_sec": 0,
                "crowding_alerts": 0,
            })
            continue
        sub = df_tel[df_tel["route_id"] == r["id"]]
        if sub.empty:
            on_time = 100.0
            avg_load = 0.0
            avg_delay = 0
            crowding = 0
        else:
            on_time = round(float((sub["schedule_delay_sec"].abs() <= 180).mean() * 100.0), 1)
            avg_load = round(float((sub["passenger_count"] / max(1, r["capacity_per_vehicle"])).mean() * 100.0), 1)
            avg_delay = int(sub["schedule_delay_sec"].mean())
            crowding = int((sub["passenger_count"] >= r["capacity_per_vehicle"] * 0.85).sum())
        results.append({
            "route_code": r["code"],
            "route_name": r["name"],
            "corridor": r["corridor"],
            "on_time_pct": on_time,
            "avg_load_pct": avg_load,
            "avg_delay_sec": avg_delay,
            "crowding_alerts": crowding,
        })
    return results
