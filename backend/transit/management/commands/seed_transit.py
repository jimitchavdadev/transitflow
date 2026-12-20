from django.core.management.base import BaseCommand
from transit.models import DisruptionNotice, TransitRoute, VehicleTelemetry


class Command(BaseCommand):
    help = "Seed TransitFlow routes, vehicle telemetry, and disruption notices"

    def handle(self, *args, **options):
        if TransitRoute.objects.exists():
            self.stdout.write("TransitFlow seed skipped: records already exist.")
            return

        r1 = TransitRoute.objects.create(code="R-38", name="Geary Rapid", corridor="Geary Blvd", capacity_per_vehicle=60)
        r2 = TransitRoute.objects.create(code="M-14", name="Mission Express", corridor="Mission St", capacity_per_vehicle=55)
        r3 = TransitRoute.objects.create(code="L-09", name="Harbor Metro", corridor="Embarcadero", capacity_per_vehicle=75)

        VehicleTelemetry.objects.create(route=r1, vehicle_id="BUS-3801", latitude=37.781, longitude=-122.432, speed_kmh=24.5, passenger_count=54, schedule_delay_sec=90)
        VehicleTelemetry.objects.create(route=r1, vehicle_id="BUS-3802", latitude=37.780, longitude=-122.415, speed_kmh=19.0, passenger_count=32, schedule_delay_sec=280)
        VehicleTelemetry.objects.create(route=r2, vehicle_id="BUS-1405", latitude=37.762, longitude=-122.419, speed_kmh=27.0, passenger_count=49, schedule_delay_sec=110)
        VehicleTelemetry.objects.create(route=r3, vehicle_id="TRAM-0901", latitude=37.795, longitude=-122.394, speed_kmh=34.0, passenger_count=40, schedule_delay_sec=45)

        DisruptionNotice.objects.create(
            route=r1,
            severity="MODERATE",
            title="Signal Priority Maintenance",
            message="Minor 4-minute headways adjustment between Fillmore and Van Ness.",
        )
        self.stdout.write("TransitFlow seed complete.")
