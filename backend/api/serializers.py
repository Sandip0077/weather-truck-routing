from rest_framework import serializers


class LocationSerializer(serializers.Serializer):
    label = serializers.CharField(max_length=160)
    longitude = serializers.FloatField(min_value=-125, max_value=-66)
    latitude = serializers.FloatField(min_value=24, max_value=50)


class AnalyzeSerializer(serializers.Serializer):
    origin = LocationSerializer()
    destination = LocationSerializer()
    departure_iso = serializers.DateTimeField()
    load_lb = serializers.FloatField(min_value=0, max_value=120000)
    interval_mi = serializers.ChoiceField(choices=[10, 25, 50], default=25)

    def validate(self, attrs):
        if (
            attrs["origin"]["longitude"] == attrs["destination"]["longitude"]
            and attrs["origin"]["latitude"] == attrs["destination"]["latitude"]
        ):
            raise serializers.ValidationError("Origin and destination must differ.")
        return attrs
