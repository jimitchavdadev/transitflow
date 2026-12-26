from django.test import TestCase
from rest_framework.test import APIClient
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

    def test_api_telemetry_crowding_and_disruptions_workflow(self):
        TransitRoute.objects.create(code="M-14", name="Mission Express", corridor="Mission St", capacity_per_vehicle=50)
        client = APIClient()

        health = client.get("/api/v1/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["status"], "ok")

        # Reject negative passenger_count & blank vehicle_id
        bad_tel = client.post(
            "/api/v1/telemetry",
            {"route_code": "M-14", "vehicle_id": " ", "latitude": 37.765, "longitude": -122.42, "passenger_count": -5},
            format="json",
        )
        self.assertEqual(bad_tel.status_code, 400)

        tel = client.post(
            "/api/v1/telemetry",
            {
                "route_code": "M-14",
                "vehicle_id": "BUS-1499",
                "latitude": 37.765,
                "longitude": -122.42,
                "passenger_count": 46,
                "schedule_delay_sec": 240,
            },
            format="json",
        )
        self.assertEqual(tel.status_code, 201)
        self.assertTrue(tel.json()["crowding_alert"])

        # Reject missing title / bogus severity
        bad_dis = client.post(
            "/api/v1/disruptions",
            {"route_code": "M-14", "severity": "BOGUS"},
            format="json",
        )
        self.assertEqual(bad_dis.status_code, 400)

        dis = client.post(
            "/api/v1/disruptions",
            {"route_code": "M-14", "severity": "HIGH", "title": "Detour on 16th St", "message": "Utility work."},
            format="json",
        )
        self.assertEqual(dis.status_code, 201)
        dis_id = dis.json()["id"]
        self.assertEqual(len(client.get("/api/v1/disruptions").json()), 1)

        res = client.patch(f"/api/v1/disruptions/{dis_id}/resolve")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(client.get("/api/v1/disruptions").json()), 0)
