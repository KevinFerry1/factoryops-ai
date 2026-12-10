from django.urls import path

from maintenance.views import AnalysisView, EquipmentHistoryView

urlpatterns = [
    path(
        "api/equipment/<str:equipment_id>/history",
        EquipmentHistoryView.as_view(),
        name="equipment-history",
    ),
    path("api/analysis", AnalysisView.as_view(), name="analysis"),
]
