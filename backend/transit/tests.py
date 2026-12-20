from django.test import TestCase
from transit.models import TransitRoute, VehicleTelemetry
from transit.services import compute_route_comparison


class TransitAnalyticsTests(TestCase):
    def test_route_comparison_calculates_adherence_and_crowding(self):
        r = TransitRoute.objects.create(code="R-38", name="Geary Rapid", corridor="Geary Blvd", capacity_per_vehicle=60)
        VehicleTelemetry.objects.create(route=r, vehicle_id="BUS-3801", latitude=37.781, longitude=-122.432, passenger_count=55, schedule_delay_sec=90)
        VehicleTelemetry.objects.create(route=r, vehicle_id="BUS-3802", latitude=37.780, longitude=-122.415, passenger_count=30, schedule_delay_sec=320)

        rows = compute_route_comparison()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["on_time_pct"], 50.0)
        self.assertEqual(rows[0]["crowding_alerts"], 1)
