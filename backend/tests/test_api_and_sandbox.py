import sys
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app  # noqa: E402
from app.schemas.models import DiagramRegion  # noqa: E402
from app.services.sympy_verify import check_equivalence  # noqa: E402


class TestPaperCueBackend(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health(self) -> None:
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")

    def test_sympy_equivalence_positive_and_negative(self) -> None:
        status_eq, _ = check_equivalence("(x + 1)^2", "x^2 + 2*x + 1")
        self.assertEqual(status_eq, "EQUIVALENT")

        status_neq, _ = check_equivalence("(x + 1)^2", "x^2 + 1")
        self.assertEqual(status_neq, "NON_EQUIVALENT")

    def test_sympy_sandbox_blocks_malicious_input(self) -> None:
        for payload in [
            "__import__('os').system('echo hacked')",
            "open('/etc/passwd').read()",
            "eval('1+1')",
        ]:
            status, _ = check_equivalence(payload, "0")
            self.assertEqual(status, "UNSUPPORTED")

    def test_bbox_validation(self) -> None:
        valid = DiagramRegion(
            step_order=1,
            label="Encoder",
            norm_bbox=[0.1, 0.2, 0.5, 0.8],
            role_summary="maps input",
        )
        self.assertEqual(len(valid.norm_bbox), 4)

        with self.assertRaises(ValidationError):
            DiagramRegion(
                step_order=1,
                label="BadBox",
                norm_bbox=[0.8, 0.2, 0.5, 0.9],
                role_summary="invalid x0 > x1",
            )

    def test_formula_sse_stream(self) -> None:
        r = self.client.post(
            "/api/v1/formulas/derive",
            json={
                "request_id": "req-1",
                "user_level": "UNDERGRAD",
                "latex_raw": "(x+1)^2",
                "verify_with_cas": True,
            },
        )
        self.assertEqual(r.status_code, 200)
        body = r.text
        self.assertIn("event: symbols_bound", body)
        self.assertIn("event: step", body)
        self.assertIn("event: cas_check", body)
        self.assertIn("EQUIVALENT", body)
        self.assertIn("event: done", body)

    def test_diagram_term_and_mindmap_endpoints(self) -> None:
        d = self.client.post(
            "/api/v1/diagrams/explain",
            json={
                "request_id": "req-2",
                "figure_label": "Figure 1",
                "image_base64": "dGVzdA==",
            },
        )
        self.assertEqual(d.status_code, 200)
        self.assertGreaterEqual(len(d.json()["regions"]), 1)

        t = self.client.post(
            "/api/v1/terms/explain",
            json={
                "request_id": "req-3",
                "term": "Self Attention",
                "context_sentence": "We use self attention to model dependencies.",
                "paper_domain": "nlp",
                "user_level": "UNDERGRAD",
            },
        )
        self.assertEqual(t.status_code, 200)
        self.assertEqual(t.json()["canonical_key"], "self_attention")

        m = self.client.post(
            "/api/v1/mindmap/suggest",
            json={
                "request_id": "req-4",
                "paper_id": "p1",
                "new_note_text": "Scaled dot-product attention reduces softmax saturation",
                "other_paper_nodes": [
                    {"node_id": "n0", "dimension": "METHOD", "title": "Additive Attention"}
                ],
            },
        )
        self.assertEqual(m.status_code, 200)
        self.assertTrue(m.json()["edges"][0]["is_cross_paper"])


if __name__ == "__main__":
    unittest.main()
