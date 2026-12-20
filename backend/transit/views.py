from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import connection
from transit.models import DisruptionNotice, TransitRoute, VehicleTelemetry
from transit.services import compute_route_comparison


@api_view(["GET"])
def health(_request):
    with connection.cursor() as cur:
        cur.execute("SELECT 1")
    return Response({"status": "ok", "service": "transitflow-api"})


@api_view(["GET"])
def route_comparison(_request):
    return Response(compute_route_comparison())


@api_view(["GET", "POST"])
def telemetry_view(request):
    if request.method == "GET":
        route_code = request.query_params.get("route")
        qs = VehicleTelemetry.objects.select_related("route").order_by("-recorded_at")[:100]
        if route_code:
            qs = VehicleTelemetry.objects.select_related("route").filter(route__code=route_code).order_by("-recorded_at")[:100]
        data = [
            {
                "id": t.id,
                "route_code": t.route.code,
                "vehicle_id": t.vehicle_id,
                "latitude": t.latitude,
                "longitude": t.longitude,
                "speed_kmh": t.speed_kmh,
                "passenger_count": t.passenger_count,
                "capacity": t.route.capacity_per_vehicle,
                "crowding_alert": t.passenger_count >= t.route.capacity_per_vehicle * 0.85,
                "schedule_delay_sec": t.schedule_delay_sec,
                "recorded_at": t.recorded_at,
            }
            for t in qs
        ]
        return Response(data)

    route = TransitRoute.objects.filter(code=request.data.get("route_code")).first()
    if not route:
        return Response({"error": "Invalid route_code"}, status=status.HTTP_400_BAD_REQUEST)
    t = VehicleTelemetry.objects.create(
        route=route,
        vehicle_id=request.data["vehicle_id"],
        latitude=float(request.data["latitude"]),
        longitude=float(request.data["longitude"]),
        speed_kmh=float(request.data.get("speed_kmh", 28.0)),
        passenger_count=int(request.data.get("passenger_count", 0)),
        schedule_delay_sec=int(request.data.get("schedule_delay_sec", 0)),
    )
    return Response({"id": t.id, "crowding_alert": t.passenger_count >= route.capacity_per_vehicle * 0.85}, status=status.HTTP_201_CREATED)


@api_view(["GET", "POST"])
def disruptions_view(request):
    if request.method == "GET":
        items = DisruptionNotice.objects.select_related("route").filter(active=True).order_by("-created_at")
        return Response([
            {"id": d.id, "route_code": d.route.code, "severity": d.severity, "title": d.title, "message": d.message, "created_at": d.created_at}
            for d in items
        ])
    route = TransitRoute.objects.filter(code=request.data.get("route_code")).first()
    if not route:
        return Response({"error": "Invalid route_code"}, status=status.HTTP_400_BAD_REQUEST)
    d = DisruptionNotice.objects.create(
        route=route,
        severity=request.data.get("severity", "MODERATE"),
        title=request.data["title"],
        message=request.data["message"],
    )
    return Response({"id": d.id, "title": d.title}, status=status.HTTP_201_CREATED)
