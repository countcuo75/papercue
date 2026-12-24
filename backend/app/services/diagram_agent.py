from app.schemas.models import (
    DiagramExplainRequest,
    DiagramExplainResponse,
    DiagramRegion,
)


def sanitize_norm_bbox(bbox: list[float]) -> list[float] | None:
    """Return a valid normalized [x0, y0, x1, y1] box or None if invalid."""
    if len(bbox) != 4:
        return None
    x0, y0, x1, y1 = [float(c) for c in bbox]
    if not (0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0):
        return None
    return [round(x0, 4), round(y0, 4), round(x1, 4), round(y1, 4)]


class DiagramAgent:
    """Parses diagrams into clickable normalized regions and step-by-step playback narration."""

    def explain(
        self,
        req: DiagramExplainRequest,
        raw_regions: list[dict] | None = None,
    ) -> DiagramExplainResponse:
        candidates = raw_regions or [
            {
                "label": "Input Encoder",
                "norm_bbox": [0.1, 0.2, 0.45, 0.55],
                "role_summary": "接收原始输入特征并映射到隐空间表示。",
                "io_spec": "In: [B, L, d_in] -> Out: [B, L, d_model]",
                "linked_keywords": ["Section 3.1"],
            },
            {
                "label": "Output Head",
                "norm_bbox": [0.55, 0.2, 0.9, 0.55],
                "role_summary": "基于上下文表征生成最终预测或概率分布。",
                "io_spec": "In: [B, L, d_model] -> Out: [B, C]",
                "linked_keywords": ["Section 3.2"],
            },
        ]

        valid_regions: list[DiagramRegion] = []
        narration: list[str] = []
        for item in candidates:
            clean_box = sanitize_norm_bbox(item.get("norm_bbox", []))
            if clean_box is None:
                continue
            step_idx = len(valid_regions) + 1
            region = DiagramRegion(
                step_order=step_idx,
                label=item["label"],
                norm_bbox=clean_box,
                role_summary=item["role_summary"],
                io_spec=item.get("io_spec"),
                linked_keywords=item.get("linked_keywords", []),
            )
            valid_regions.append(region)
            narration.append(f"第 {step_idx} 步：{region.label} — {region.role_summary}")

        return DiagramExplainResponse(
            request_id=req.request_id,
            overview=f"{req.figure_label} 展示核心模块间的数据流与层次结构。",
            regions=valid_regions,
            playback_narration=narration,
        )
