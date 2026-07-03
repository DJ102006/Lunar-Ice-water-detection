from rest_framework import serializers


class LunarImageAnalysisSerializer(serializers.Serializer):
    image = serializers.ImageField()
    region = serializers.ChoiceField(
        choices=("north", "south", "unknown"),
        default="unknown",
        required=False,
    )
