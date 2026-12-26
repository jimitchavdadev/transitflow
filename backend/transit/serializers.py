from rest_framework import serializers

ALLOWED_SEVERITIES = ("MODERATE", "HIGH", "CRITICAL")


class TelemetryInputSerializer(serializers.Serializer):
    route_code = serializers.CharField(max_length=16)
    vehicle_id = serializers.CharField(max_length=32)
    latitude = serializers.FloatField(min_value=-90.0, max_value=90.0)
    longitude = serializers.FloatField(min_value=-180.0, max_value=180.0)
    speed_kmh = serializers.FloatField(min_value=0.0, max_value=160.0, default=28.0)
    passenger_count = serializers.IntegerField(min_value=0, max_value=400, default=0)
    schedule_delay_sec = serializers.IntegerField(min_value=-3600, max_value=7200, default=0)

    def validate_vehicle_id(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("vehicle_id cannot be blank")
        return cleaned


class DisruptionInputSerializer(serializers.Serializer):
    route_code = serializers.CharField(max_length=16)
    severity = serializers.ChoiceField(choices=ALLOWED_SEVERITIES, default="MODERATE")
    title = serializers.CharField(max_length=160)
    message = serializers.CharField(max_length=2000)

    def validate_title(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("title cannot be blank")
        return cleaned

    def validate_message(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("message cannot be blank")
        return cleaned
