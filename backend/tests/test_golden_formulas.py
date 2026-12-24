import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.schemas.models import FormulaDeriveRequest  # noqa: E402
from app.services.formula_agent import FormulaAgent  # noqa: E402
from app.services.sympy_verify import check_equivalence  # noqa: E402

GOLDEN_PATH = Path(__file__).parent / "golden_eval" / "formulas_golden.json"


class TestGoldenFormulasT3(unittest.TestCase):
    def test_golden_20_formulas_meet_acceptance_thresholds(self) -> None:
        items = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(items), 20)

        pos_total = pos_fp = 0
        neg_total = neg_detected = 0

        for item in items:
            status, note = check_equivalence(item["lhs"], item["rhs"])
            if item["expected"] == "EQUIVALENT":
                pos_total += 1
                if status != "EQUIVALENT":
                    pos_fp += 1
            else:
                neg_total += 1
                if status == "NON_EQUIVALENT":
                    neg_detected += 1

        neg_detection_rate = neg_detected / neg_total
        false_positive_rate = pos_fp / pos_total

        self.assertGreaterEqual(neg_detection_rate, 0.90, f"Negative detection rate too low: {neg_detection_rate}")
        self.assertLessEqual(false_positive_rate, 0.10, f"False positive rate too high: {false_positive_rate}")

    def test_formula_agent_emits_warning_on_mismatch(self) -> None:
        agent = FormulaAgent()
        req = FormulaDeriveRequest(
            request_id="golden-warn-1",
            user_level="UNDERGRAD",
            latex_raw="(x + 1)^2 = x^2 + 1",
            verify_with_cas=True,
        )
        events = agent.derive_events(
            req,
            candidate_steps=[
                {
                    "step_index": 1,
                    "hint_text": "检查展开后的交叉项",
                    "derivation_latex": "(x + 1)^2 = x^2 + 1",
                    "explanation": "故意植入错误的负样本步骤",
                    "assumptions": [],
                    "lhs": "(x + 1)^2",
                    "rhs": "x^2 + 1",
                }
            ],
        )
        names = [e[0] for e in events]
        self.assertIn("warning", names)
        done_payload = dict(events[-1][1])
        self.assertEqual(done_payload["verify_status"], "WARNING")


if __name__ == "__main__":
    unittest.main()
