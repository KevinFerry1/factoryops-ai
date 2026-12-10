import httpx2
from django.core.exceptions import ValidationError as DjangoValidationError
from pydantic import ValidationError as ModelValidationError
from rest_framework import status
from rest_framework.authentication import BasicAuthentication
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import BasePermission
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from analyze_maintenance import AnalysisError

from .analysis import analyze_history
from .models import Machine, validate_equipment_id
from .serializers import AnalysisRequestSerializer, EquipmentHistorySerializer


def get_machine(equipment_id):
    try:
        return Machine.objects.get(equipment_id=equipment_id)
    except Machine.DoesNotExist as error:
        raise NotFound("No machine found for this equipment ID.") from error


class CanViewMaintenanceHistory(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.has_perm(
            "maintenance.view_maintenanceevent"
        )


class MaintenanceAPIView(APIView):
    authentication_classes = [BasicAuthentication]
    permission_classes = [CanViewMaintenanceHistory]
    renderer_classes = [JSONRenderer]


class EquipmentHistoryView(MaintenanceAPIView):
    def get(self, request, equipment_id):
        try:
            validate_equipment_id(equipment_id)
        except DjangoValidationError as error:
            raise ValidationError({"equipment_id": error.messages}) from error

        machine = get_machine(equipment_id)
        return Response(EquipmentHistorySerializer(machine).data)


class AnalysisView(MaintenanceAPIView):
    def post(self, request):
        inputs = AnalysisRequestSerializer(data=request.data)
        inputs.is_valid(raise_exception=True)
        machine = get_machine(inputs.validated_data["equipment_id"])

        try:
            run = analyze_history(
                machine=machine,
                question=inputs.validated_data["question"],
                requested_by=request.user,
            )
        except httpx2.TimeoutException:
            return Response(
                {"detail": "The local Ollama request timed out."},
                status=status.HTTP_504_GATEWAY_TIMEOUT,
            )
        except (httpx2.HTTPError, AnalysisError, ModelValidationError):
            return Response(
                {"detail": "The local model did not return a usable analysis."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response(
            {"run_id": run.pk, "equipment_id": machine.equipment_id, "status": run.status, **run.result},
            status=status.HTTP_201_CREATED,
        )
