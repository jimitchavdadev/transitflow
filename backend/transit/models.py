from django.db import models


class TransitRoute(models.Model):
    code = models.CharField(max_length=16, unique=True)
    name = models.CharField(max_length=120)
    corridor = models.CharField(max_length=120)
    headway_minutes = models.IntegerField(default=10)
    capacity_per_vehicle = models.IntegerField(default=65)


class VehicleTelemetry(models.Model):
    route = models.ForeignKey(TransitRoute, on_delete=models.CASCADE, related_name="telemetry")
    vehicle_id = models.CharField(max_length=32)
    latitude = models.FloatField()
    longitude = models.FloatField()
    speed_kmh = models.FloatField(default=28.0)
    passenger_count = models.IntegerField(default=0)
    schedule_delay_sec = models.IntegerField(default=0)
    recorded_at = models.DateTimeField(auto_now_add=True)


class DisruptionNotice(models.Model):
    route = models.ForeignKey(TransitRoute, on_delete=models.CASCADE, related_name="disruptions")
    severity = models.CharField(max_length=16, default="MODERATE")
    title = models.CharField(max_length=160)
    message = models.TextField()
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
