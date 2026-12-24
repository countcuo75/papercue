from app.schemas.models import (
    DiagramExplainRequest,
    DiagramExplainResponse,
    DiagramRegion,
    FormulaDeriveRequest,
    MindmapSuggestRequest,
    MindmapSuggestResponse,
    MindmapSuggestedEdge,
    MindmapSuggestedNode,
    TermExplainRequest,
    TermExplainResponse,
)
from app.services.sympy_verify import check_equivalence


class MockLlmAdapter:
    """Deterministic mock adapter for local dev, unit tests, and CI without API keys."""

    def derive_formula_events(self, req: FormulaDeriveRequest) -> list[tuple[str, dict]]:
        events: list[tuple[str, dict]] = []
        events.append(
            (
                "symbols_bound",
                {
                    "symbols": [
                        s.model_dump() for s in req.known_symbols
                    ]
                    or [{"latex_symbol": "x", "meaning": "input variable", "shape_or_unit": "scalar"}]
                },
            )
        )
        step_1 = {
            "step_index": 1,
            "hint_text": "先确认公式左侧的目标量与右侧归一化因子。",
            "derivation_latex": "(x + 1)^2 = x^2 + 2*x + 1",
            "explanation": "展开二次项以观察交叉项贡献。",
            "assumptions": ["变量为实数域上的可微标量"],
        }
        events.append(("step", step_1))

        if req.verify_with_cas:
            status, note = check_equivalence("(x + 1)^2", "x^2 + 2*x + 1")
            events.append(
                ("cas_check", {"step_index": 1, "result": status, "note": note})
            )

        events.append(
            ("done", {"request_id": req.request_id, "verify_status": "VERIFIED"})
        )
        return events

    def explain_diagram(self, req: DiagramExplainRequest) -> DiagramExplainResponse:
        return DiagramExplainResponse(
            request_id=req.request_id,
            overview=f"{req.figure_label} 展示核心模块间的数据流与层次结构。",
            regions=[
                DiagramRegion(
                    step_order=1,
                    label="Input Encoder",
                    norm_bbox=[0.1, 0.2, 0.45, 0.55],
                    role_summary="接收原始输入特征并映射到隐空间表示。",
                    io_spec="In: [B, L, d_in] -> Out: [B, L, d_model]",
                    linked_keywords=["Section 3.1"],
                ),
                DiagramRegion(
                    step_order=2,
                    label="Output Head",
                    norm_bbox=[0.55, 0.2, 0.9, 0.55],
                    role_summary="基于上下文表征生成最终预测或概率分布。",
                    io_spec="In: [B, L, d_model] -> Out: [B, C]",
                    linked_keywords=["Section 3.2"],
                ),
            ],
            playback_narration=[
                "第 1 步：数据进入 Input Encoder 完成维度映射。",
                "第 2 步：表征传递至 Output Head 输出最终结果。",
            ],
        )

    def explain_term(self, req: TermExplainRequest) -> TermExplainResponse:
        key = req.term.strip().lower().replace(" ", "_")
        return TermExplainResponse(
            request_id=req.request_id,
            canonical_key=key,
            display_name=req.term.strip(),
            intuition_text=f"可以把 {req.term.strip()} 想象为一种帮助模型抓住关键信息的筛选机制。",
            standard_def=f"{req.term.strip()} 是 {req.paper_domain} 领域中的常见核心概念（Mock 占位定义）。",
            paper_context_def=f"在当前上下文句中，{req.term.strip()} 用于约束或解释核心机制。",
            prereq_tags=["linear_algebra"] if req.user_level == "UNDERGRAD" else [],
            confidence=0.85,
        )

    def suggest_mindmap(self, req: MindmapSuggestRequest) -> MindmapSuggestResponse:
        node = MindmapSuggestedNode(
            dimension="METHOD",
            title=req.new_note_text[:24].strip() or "核心方法笔记",
            summary=req.new_note_text[:120],
            anchor_type=req.anchor_type,
            anchor_ref_id=req.anchor_ref_id,
            source_page=req.source_page,
        )
        edges: list[MindmapSuggestedEdge] = []
        if req.other_paper_nodes:
            target = req.other_paper_nodes[0]
            edges.append(
                MindmapSuggestedEdge(
                    from_title=node.title,
                    to_title=target.title,
                    relation_type="EXTENDS",
                    rationale="Mock 建议：当前笔记与历史论文节点主题相近。",
                    is_cross_paper=True,
                )
            )
        return MindmapSuggestResponse(
            request_id=req.request_id,
            nodes=[node],
            edges=edges,
        )
