import re
from xml.etree.ElementTree import Element, SubElement, tostring

from app.schemas.models import (
    MindmapNodeInput,
    MindmapSuggestRequest,
    MindmapSuggestResponse,
    MindmapSuggestedEdge,
    MindmapSuggestedNode,
)

DEFAULT_SKELETON_DIMENSIONS = [
    ("PROBLEM", "研究问题"),
    ("METHOD", "核心方法"),
    ("ASSUMPTION_MATH", "关键假设与公式"),
    ("EXPERIMENT_LIMIT", "实验与局限"),
]

_STOPWORDS = {"the", "and", "for", "with", "that", "this", "from", "using", "into", "model"}


def _keywords(text: str) -> set[str]:
    tokens = re.findall(r"[a-zA-Z]{4,}", text.lower())
    return {t for t in tokens if t not in _STOPWORDS}


class MindmapAgent:
    """Manages 4D paper skeletons, anchored node suggestions, and Markdown/OPML exports."""

    def build_default_skeleton(self, paper_title: str) -> list[dict]:
        return [
            {
                "dimension": dim,
                "title": label,
                "summary": f"{paper_title} — {label}",
            }
            for dim, label in DEFAULT_SKELETON_DIMENSIONS
        ]

    def suggest(self, req: MindmapSuggestRequest) -> MindmapSuggestResponse:
        note_dim = "METHOD"
        if req.anchor_type == "FORMULA":
            note_dim = "ASSUMPTION_MATH"
        elif any(k in req.new_note_text.lower() for k in ("limit", "ablation", "error", "局限", "实验")):
            note_dim = "EXPERIMENT_LIMIT"
        elif any(k in req.new_note_text.lower() for k in ("problem", "bottleneck", "问题", "挑战")):
            note_dim = "PROBLEM"

        node = MindmapSuggestedNode(
            dimension=note_dim,
            title=req.new_note_text[:28].strip() or "阅读笔记节点",
            summary=req.new_note_text[:160],
            anchor_type=req.anchor_type,
            anchor_ref_id=req.anchor_ref_id,
            source_page=req.source_page,
        )

        edges: list[MindmapSuggestedEdge] = []
        note_kw = _keywords(req.new_note_text)
        for other in req.other_paper_nodes:
            other_kw = _keywords(f"{other.title} {other.summary}")
            overlap = note_kw & other_kw
            if overlap:
                edges.append(
                    MindmapSuggestedEdge(
                        from_title=node.title,
                        to_title=other.title,
                        relation_type="EXTENDS",
                        rationale=f"共享核心关键词：{', '.join(sorted(overlap)[:3])}",
                        is_cross_paper=True,
                    )
                )

        return MindmapSuggestResponse(
            request_id=req.request_id,
            nodes=[node],
            edges=edges,
        )

    def export_markdown(self, paper_title: str, nodes: list[MindmapSuggestedNode]) -> str:
        lines = [f"# {paper_title}", ""]
        by_dim: dict[str, list[MindmapSuggestedNode]] = {}
        for n in nodes:
            by_dim.setdefault(n.dimension, []).append(n)
        for dim, label in DEFAULT_SKELETON_DIMENSIONS:
            lines.append(f"## {label}")
            for n in by_dim.get(dim, []):
                page_ref = f" [p.{n.source_page}]" if n.source_page else ""
                lines.append(f"- **{n.title}**{page_ref}: {n.summary}")
            lines.append("")
        return "\n".join(lines).strip() + "\n"

    def export_opml(self, paper_title: str, nodes: list[MindmapSuggestedNode]) -> str:
        opml = Element("opml", version="2.0")
        head = SubElement(opml, "head")
        title_el = SubElement(head, "title")
        title_el.text = paper_title
        body = SubElement(opml, "body")
        root = SubElement(body, "outline", text=paper_title)

        dim_map: dict[str, Element] = {}
        for dim, label in DEFAULT_SKELETON_DIMENSIONS:
            dim_map[dim] = SubElement(root, "outline", text=label)

        for n in nodes:
            parent = dim_map.get(n.dimension, root)
            note = n.summary + (f" [p.{n.source_page}]" if n.source_page else "")
            SubElement(parent, "outline", text=n.title, _note=note)

        return '<?xml version="1.0" encoding="UTF-8"?>\n' + tostring(opml, encoding="unicode")
