from app.schemas.models import FormulaDeriveRequest
from app.services.sympy_verify import check_equivalence


class FormulaAgent:
    """Coordinates symbol binding, anti-spoiler progressive steps, and SymPy verification."""

    def derive_events(
        self,
        req: FormulaDeriveRequest,
        candidate_steps: list[dict] | None = None,
    ) -> list[tuple[str, dict]]:
        events: list[tuple[str, dict]] = []
        bound_symbols = [s.model_dump() for s in req.known_symbols] or [
            {"latex_symbol": "x", "meaning": "input variable", "shape_or_unit": "scalar"}
        ]
        events.append(("symbols_bound", {"symbols": bound_symbols}))

        steps = candidate_steps or [
            {
                "step_index": 1,
                "hint_text": "先确认公式左侧的目标量与右侧归一化因子。",
                "derivation_latex": "(x + 1)^2 = x^2 + 2*x + 1",
                "explanation": "展开二次项以观察交叉项贡献。",
                "assumptions": ["变量为实数域上的可微标量"],
                "lhs": "(x + 1)^2",
                "rhs": "x^2 + 2*x + 1",
            }
        ]

        overall_status = "VERIFIED" if req.verify_with_cas else "UNVERIFIED"
        for step in steps:
            public_step = {
                "step_index": step["step_index"],
                "hint_text": step["hint_text"],
                "derivation_latex": step["derivation_latex"],
                "explanation": step["explanation"],
                "assumptions": step.get("assumptions", []),
            }
            events.append(("step", public_step))

            if req.verify_with_cas and step.get("lhs") and step.get("rhs"):
                status, note = check_equivalence(step["lhs"], step["rhs"])
                events.append(
                    (
                        "cas_check",
                        {
                            "step_index": step["step_index"],
                            "result": status,
                            "note": note,
                        },
                    )
                )
                if status == "NON_EQUIVALENT":
                    overall_status = "WARNING"
                    events.append(
                        (
                            "warning",
                            {
                                "step_index": step["step_index"],
                                "code": "ALGEBRAIC_MISMATCH",
                                "message": "检测到前后步骤代数不等价，可能存在跳步或笔误。",
                            },
                        )
                    )
                elif status == "UNSUPPORTED" and overall_status == "VERIFIED":
                    overall_status = "UNVERIFIED"

        events.append(("done", {"request_id": req.request_id, "verify_status": overall_status}))
        return events
