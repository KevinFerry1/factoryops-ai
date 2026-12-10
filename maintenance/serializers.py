from rest_framework import serializers

from .models import Machine, MaintenanceEvent, validate_equipment_id


class MaintenanceEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaintenanceEvent
        fields = ("record_id", "occurred_on", "fault", "observations", "checks_performed")
        read_only_fields = fields


class EquipmentHistorySerializer(serializers.ModelSerializer):
    events = MaintenanceEventSerializer(many=True, read_only=True)

    class Meta:
        model = Machine
        fields = ("equipment_id", "name", "events")
        read_only_fields = fields


class AnalysisRequestSerializer(serializers.Serializer):
    equipment_id = serializers.CharField(trim_whitespace=False, validators=[validate_equipment_id])
    question = serializers.CharField(max_length=500)
