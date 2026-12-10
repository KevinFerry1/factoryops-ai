from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models

validate_equipment_id = RegexValidator(
    regex=r"\AM-[0-9]{3}\Z",
    message="Use an equipment ID in the form M-204.",
)


class Machine(models.Model):
    equipment_id = models.CharField(
        max_length=5, unique=True, validators=[validate_equipment_id]
    )
    name = models.CharField(max_length=100)


class MaintenanceEvent(models.Model):
    record_id = models.CharField(max_length=20, unique=True)
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT, related_name="events")
    occurred_on = models.DateField()
    fault = models.CharField(max_length=50)
    observations = models.TextField()
    checks_performed = models.TextField()

    class Meta:
        ordering = ["-occurred_on", "record_id"]


class AnalysisRun(models.Model):
    class Status(models.TextChoices):
        ANSWERED = "answered", "Answered"
        INSUFFICIENT_EVIDENCE = "insufficient_evidence", "Insufficient evidence"

    machine = models.ForeignKey(Machine, on_delete=models.PROTECT, related_name="analysis_runs")
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    question = models.CharField(max_length=500)
    status = models.CharField(max_length=24, choices=Status.choices)
    model_name = models.CharField(max_length=255, blank=True)
    result = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
