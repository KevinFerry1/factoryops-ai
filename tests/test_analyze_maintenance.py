import json
import unittest

import httpx2
from pydantic import ValidationError

from analyze_maintenance import AnalysisError, MaintenanceAnalysis, SAMPLE_NOTE, analyze_note


class AnalyzeNoteTests(unittest.TestCase):
    def setUp(self):
        self.result = {
            "equipment_id": "M-204",
            "observations": ["Dust covered the ventilation grille."],
            "possible_causes": ["Restricted airflow may have contributed to heating."],
            "evidence_ids": ["ME-001"],
            "caveats": ["A single note cannot establish root cause."],
        }

    def client_for(self, *, content=None, done=True, done_reason="stop", http_status=200):
        self.requests = []
        if content is None:
            content = json.dumps(self.result)

        def respond(request):
            self.requests.append(request)
            return httpx2.Response(
                http_status,
                json={
                    "message": {"role": "assistant", "content": content},
                    "done": done,
                    "done_reason": done_reason,
                },
            )

        client = httpx2.Client(
            base_url="http://127.0.0.1:11434",
            transport=httpx2.MockTransport(respond),
        )
        self.addCleanup(client.close)
        return client

    def test_parses_a_grounded_analysis_and_sends_the_schema(self):
        analysis = analyze_note(self.client_for(), SAMPLE_NOTE)

        self.assertIsInstance(analysis, MaintenanceAnalysis)
        self.assertEqual(json.loads(analysis.model_dump_json()), self.result)
        (request,) = self.requests
        self.assertEqual((request.method, request.url.path), ("POST", "/api/chat"))
        self.assertNotIn("Authorization", request.headers)
        body = json.loads(request.content)
        self.assertEqual(body["model"], "qwen3.5:4b-q4_K_M")
        self.assertFalse(body["think"])
        self.assertFalse(body["stream"])
        self.assertEqual(body["options"]["num_predict"], 400)
        self.assertNotIn("num_gpu", body["options"])
        instructions, note = body["messages"]
        self.assertEqual(instructions["role"], "system")
        self.assertEqual(note["role"], "user")
        self.assertEqual(json.loads(note["content"])["record_id"], "ME-001")
        self.assertFalse(body["format"]["additionalProperties"])
        self.assertEqual(set(body["format"]["required"]), set(self.result))

    def test_accepts_a_configured_model(self):
        analyze_note(self.client_for(), SAMPLE_NOTE, model="another-local-model:4b")

        (request,) = self.requests
        self.assertEqual(json.loads(request.content)["model"], "another-local-model:4b")

    def test_cpu_mode_disables_gpu_for_the_request(self):
        analyze_note(self.client_for(), SAMPLE_NOTE, cpu=True)

        (request,) = self.requests
        options = json.loads(request.content)["options"]
        self.assertEqual(options["num_gpu"], 0)
        self.assertEqual(options["num_ctx"], 2048)
        self.assertEqual(options["num_predict"], 400)

    def test_rejects_an_invented_evidence_id(self):
        self.result["evidence_ids"] = ["ME-999"]

        with self.assertRaisesRegex(AnalysisError, "unknown evidence ID"):
            analyze_note(self.client_for(), SAMPLE_NOTE)

    def test_rejects_claims_without_evidence(self):
        self.result["evidence_ids"] = []

        with self.assertRaisesRegex(AnalysisError, "without an evidence ID"):
            analyze_note(self.client_for(), SAMPLE_NOTE)

    def test_rejects_a_response_with_the_wrong_field_type(self):
        self.result["observations"] = "Dust covered the ventilation grille."

        with self.assertRaises(ValidationError):
            analyze_note(self.client_for(), SAMPLE_NOTE)

    def test_rejects_empty_content(self):
        with self.assertRaisesRegex(AnalysisError, "no structured analysis"):
            analyze_note(self.client_for(content=""), SAMPLE_NOTE)

    def test_rejects_an_incomplete_response(self):
        for done, reason in ((False, None), (True, "length")):
            with self.subTest(done=done, reason=reason):
                with self.assertRaisesRegex(AnalysisError, "did not complete"):
                    analyze_note(self.client_for(done=done, done_reason=reason), SAMPLE_NOTE)

    def test_rejects_an_invalid_chat_response(self):
        with self.assertRaises(ValidationError):
            analyze_note(self.client_for(content=["unexpected list"]), SAMPLE_NOTE)

    def test_reports_an_http_failure_before_parsing(self):
        with self.assertRaises(httpx2.HTTPStatusError) as failure:
            analyze_note(self.client_for(http_status=404), SAMPLE_NOTE)

        self.assertEqual(failure.exception.response.status_code, 404)

    def test_rejects_an_incorrect_equipment_id(self):
        self.result["equipment_id"] = "M-999"

        with self.assertRaisesRegex(AnalysisError, "equipment ID does not match the note"):
            analyze_note(self.client_for(), SAMPLE_NOTE)
