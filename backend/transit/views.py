from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import connection
from transit.models import DisruptionNotice, TransitRoute, VehicleTelemetry
from transit.serializers import DisruptionInputSerializer, TelemetryInputSerializer
from transit.services import compute_route_comparison


@api_view(["GET"])
def health(_request):
    db_ok = False
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT 1")
        db_ok = True
    except Exception:
        db_ok = False
    code = status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE
    return Response({"status": "ok" if db_ok else "degraded", "service": "transitflow-api", "db": db_ok}, status=code)


@api_view(["GET"])
def route_comparison(_request):
    return Response(compute_route_comparison())


@api_view(["GET", "POST"])
def telemetry_view(request):
    if request.method == "GET":
        route_code = request.query_params.get("route")
        qs = VehicleTelemetry.objects.select_related("route").order_by("-recorded_at")
        if route_code:
            qs = qs.filter(route__code=route_code)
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
            for t in qs[:100]
        ]
        return Response(data)

    ser = TelemetryInputSerializer(data=request.data)
    if not ser.is_valid():
        return Response({"error": "Invalid telemetry payload", "details": ser.errors}, status=status.HTTP_400_BAD_REQUEST)
    payload = ser.validated_data
    route = TransitRoute.objects.filter(code=payload["route_code"]).first()
    if not route:
        return Response({"error": "Invalid route_code"}, status=status.HTTP_400_BAD_REQUEST)
    t = VehicleTelemetry.objects.create(
        route=route,
        vehicle_id=payload["vehicle_id"],
        latitude=payload["latitude"],
        longitude=payload["longitude"],
        speed_kmh=payload["speed_kmh"],
        passenger_count=payload["passenger_count"],
        schedule_delay_sec=payload["schedule_delay_sec"],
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
    ser = DisruptionInputSerializer(data=request.data)
    if not ser.is_valid():
        return Response({"error": "Invalid disruption payload", "details": ser.errors}, status=status.HTTP_400_BAD_REQUEST)
    payload = ser.validated_data
    route = TransitRoute.objects.filter(code=payload["route_code"]).first()
    if not route:
        return Response({"error": "Invalid route_code"}, status=status.HTTP_400_BAD_REQUEST)
    d = DisruptionNotice.objects.create(
        route=route,
        severity=payload["severity"],
        title=payload["title"],
        message=payload["message"],
    )
    return Response({"id": d.id, "title": d.title, "severity": d.severity}, status=status.HTTP_201_CREATED)


@api_view(["PATCH"])
def resolve_disruption(_request, pk: int):
    d = DisruptionNotice.objects.filter(id=pk).first()
    if not d:
        return Response({"error": "Disruption not found"}, status=status.HTTP_404_NOT_FOUND)
    if not d.active:
        return Response({"error": "Disruption is already resolved"}, status=status.HTTP_409_CONFLICT)
    d.active = False
    d.save(update_fields=["active"])
    return Response({"id": d.id, "active": d.active})
