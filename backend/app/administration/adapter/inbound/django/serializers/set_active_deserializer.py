from typing import Any

from rest_framework import serializers


class SetActiveDeserializer(serializers.Serializer[dict[str, Any]]):
    is_active = serializers.BooleanField()
