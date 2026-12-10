import json
from base64 import b64encode
from io import StringIO
from unittest.mock import patch

import httpx2
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import AnalysisRun, Machine, MaintenanceEvent

TEST_PASSWORD = "history-test-password"


class MaintenanceAPITestCase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_maintenance", stdout=StringIO())
        users = get_user_model().objects
        reader = users.create_user(username="reader", password=TEST_PASSWORD)
        reader.user_permissions.add(
            Permission.objects.get(
                content_type__app_label="maintenance", codename="view_maintenanceevent"
            )
        )
        users.create_user(username="unprivileged", password=TEST_PASSWORD)

    def authenticate(self, username="reader"):
        encoded = b64encode(f"{username}:{TEST_PASSWORD}".encode()).decode()
        self.client.credentials(HTTP_AUTHORIZATION=f"Basic {encoded}")


class EquipmentHistoryTests(MaintenanceAPITestCase):
    def history_url(self, equipment_id="M-204"):
        return reverse("equipment-history", kwargs={"equipment_id": equipment_id})

    def test_history_filters_by_machine_and_sorts_newest_first(self):
        self.authenticate()
        response = self.client.get(self.history_url())

        self.assertEqual(response.status_code, 200)
        history = response.json()
        self.assertEqual(history["equipment_id"], "M-204")
        self.assertEqual(history["name"], "Packaging conveyor drive motor")
        events = history["events"]
        self.assertEqual(
            [event["record_id"] for event in events], ["ME-003", "ME-002", "ME-001"]
        )
        self.assertEqual(
            [event["occurred_on"] for event in events], ["2026-12-08", "2026-12-05", "2026-12-02"]
        )
        for event in events:
            self.assertEqual(event["fault"], "overheating")
            self.assertTrue(event["observations"])
            self.assertTrue(event["checks_performed"])

        response = self.client.get(self.history_url("M-305"))

        self.assertEqual(response.status_code, 200)
        history = response.json()
        self.assertEqual(history["equipment_id"], "M-305")
        events = history["events"]
        self.assertEqual(
            [event["record_id"] for event in events], ["ME-004", "ME-005"]
        )
        self.assertEqual(
            [event["occurred_on"] for event in events], ["2026-12-07", "2026-12-06"]
        )

    def test_unknown_machine_returns_404(self):
        self.authenticate()
        response = self.client.get(self.history_url("M-999"))

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "No machine found for this equipment ID.")

    def test_malformed_machine_id_returns_400(self):
        self.authenticate()
        response = self.client.get(self.history_url("204"))

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["equipment_id"], ["Use an equipment ID in the form M-204."])

    def test_known_machine_without_events_returns_empty_history(self):
        Machine.objects.create(equipment_id="M-900", name="New conveyor")
        self.authenticate()
        response = self.client.get(self.history_url("M-900"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["events"], [])

    def test_request_without_credentials_returns_401(self):
        response = self.client.get(self.history_url())

        self.assertEqual(response.status_code, 401)
        self.assertTrue(response.headers["WWW-Authenticate"].startswith("Basic"))

    def test_request_without_permission_returns_403_before_machine_lookup(self):
        self.authenticate("unprivileged")
        for equipment_id in ("M-204", "M-999"):
            with self.subTest(equipment_id=equipment_id):
                self.assertEqual(self.client.get(self.history_url(equipment_id)).status_code, 403)

    def test_writes_return_405(self):
        self.authenticate()
        for method in (self.client.post, self.client.put, self.client.patch, self.client.delete):
            with self.subTest(method=method.__name__):
                self.assertEqual(method(self.history_url(), {}, format="json").status_code, 405)

    def test_reseeding_keeps_stable_record_ids_without_duplicates(self):
        original_pks = dict(MaintenanceEvent.objects.values_list("record_id", "pk"))
        call_command("seed_maintenance", stdout=StringIO())

        self.assertEqual(Machine.objects.count(), 5)
        self.assertEqual(len(original_pks), 24)
        self.assertEqual(dict(MaintenanceEvent.objects.values_list("record_id", "pk")), original_pks)


class AnalysisTests(MaintenanceAPITestCase):
    def setUp(self):
        self.authenticate()
        self.requests = []
        self.question = "What did maintenance already check the last three times M-204 overheated?"

    def request_analysis(self, equipment_id="M-204", question=None):
        return self.client.post(
            reverse("analysis"),
            {"equipment_id": equipment_id, "question": self.question if question is None else question},
            format="json",
        )

    def mock_model(self, selection=None, *, error=None):
        def respond(request):
            self.requests.append(json.loads(request.content))
            if error is not None:
                raise error
            content = selection if isinstance(selection, str) else json.dumps(selection)
            return httpx2.Response(200, json={
                "done": True, "done_reason": "stop", "message": {"content": content},
            })

        client = httpx2.Client(
            base_url="http://127.0.0.1:11434", transport=httpx2.MockTransport(respond),
        )
        return patch("maintenance.analysis.ollama_client", return_value=client)

    def test_persists_an_answer_from_three_source_records(self):
        selection = {
            "equipment_id": "M-204",
            "status": "answered",
            "citations": [
                {"record_id": record_id, "field": "checks_performed"}
                for record_id in ("ME-001", "ME-003", "ME-002")
            ],
        }
        with self.mock_model(selection):
            response = self.request_analysis()

        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["status"], "answered")
        findings = data["findings"]
        records = list(MaintenanceEvent.objects.filter(machine__equipment_id="M-204"))
        self.assertEqual([finding["record_id"] for finding in findings], ["ME-003", "ME-002", "ME-001"])
        self.assertEqual([finding["text"] for finding in findings], [record.checks_performed for record in records])
        model_request, = self.requests
        prompt = json.loads(model_request["messages"][1]["content"])
        self.assertEqual(prompt["maintenance_question"], self.question)
        self.assertEqual([record["record_id"] for record in prompt["records"]], ["ME-003", "ME-002", "ME-001"])
        self.assertNotIn("tools", model_request)
        run = AnalysisRun.objects.get(pk=data["run_id"])
        self.assertEqual(run.question, self.question)
        self.assertEqual(run.requested_by.username, "reader")
        self.assertEqual(run.machine.equipment_id, "M-204")
        self.assertEqual(run.status, "answered")
        self.assertEqual(run.result, {"findings": findings, "caveats": []})

    def test_records_insufficient_evidence_as_a_completed_run(self):
        selection = {"equipment_id": "M-204", "status": "insufficient_evidence", "citations": []}
        with self.mock_model(selection):
            response = self.request_analysis(question="What was the unloaded current on December 8?")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "insufficient_evidence")
        self.assertEqual(response.json()["findings"], [])
        self.assertTrue(response.json()["caveats"])
        self.assertEqual(AnalysisRun.objects.get().status, "insufficient_evidence")

    def test_empty_machine_history_skips_ollama(self):
        Machine.objects.create(equipment_id="M-900", name="New conveyor")
        with patch("maintenance.analysis.ollama_client") as model_client:
            response = self.request_analysis("M-900")

        model_client.assert_not_called()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "insufficient_evidence")
        self.assertEqual(AnalysisRun.objects.get().model_name, "")

    def test_rejects_citations_outside_the_three_newest_records(self):
        for record_id in ("ME-006", "ME-004", "ME-999"):
            with self.subTest(record_id=record_id):
                selection = {
                    "equipment_id": "M-410",
                    "status": "answered",
                    "citations": [{"record_id": record_id, "field": "observations"}],
                }
                with self.mock_model(selection):
                    response = self.request_analysis("M-410")
                self.assertEqual(response.status_code, 502)

        model_records = json.loads(self.requests[0]["messages"][1]["content"])["records"]
        self.assertEqual([record["record_id"] for record in model_records], ["ME-011", "ME-010", "ME-009"])
        self.assertFalse(AnalysisRun.objects.exists())

    def test_rejects_invalid_model_replies_without_saving_a_run(self):
        reply = {"equipment_id": "M-204", "status": "answered", "citations": []}
        citation = {"record_id": "ME-001", "field": "observations"}
        for selection in (
            reply,
            {**reply, "equipment_id": "M-305", "citations": [citation]},
            {**reply, "citations": [citation, citation]},
            {**reply, "citations": [{**citation, "field": "fault"}]},
            "not JSON",
        ):
            with self.subTest(selection=selection), self.mock_model(selection):
                self.assertEqual(self.request_analysis().status_code, 502)

        self.assertFalse(AnalysisRun.objects.exists())

    def test_validates_input_and_lookup_before_calling_ollama(self):
        with patch("maintenance.analysis.ollama_client") as model_client:
            self.assertEqual(self.request_analysis("204").status_code, 400)
            self.assertEqual(self.request_analysis(question=" ").status_code, 400)
            self.assertEqual(self.request_analysis(question="a" * 501).status_code, 400)
            self.assertEqual(self.request_analysis("M-999").status_code, 404)

        model_client.assert_not_called()
        self.assertFalse(AnalysisRun.objects.exists())

    def test_checks_permission_before_calling_ollama(self):
        with patch("maintenance.analysis.ollama_client") as model_client:
            self.client.credentials()
            self.assertEqual(self.request_analysis().status_code, 401)
            self.authenticate("unprivileged")
            self.assertEqual(self.request_analysis().status_code, 403)

        model_client.assert_not_called()
        self.assertFalse(AnalysisRun.objects.exists())

    def test_model_timeout_returns_504_without_saving_a_run(self):
        with self.mock_model(error=httpx2.ReadTimeout("local timeout")):
            response = self.request_analysis()

        self.assertEqual(response.status_code, 504)
        self.assertFalse(AnalysisRun.objects.exists())
