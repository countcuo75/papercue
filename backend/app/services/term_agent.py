import re

from app.schemas.models import TermExplainRequest, TermExplainResponse

_DOMAIN_PREREQS: dict[str, list[str]] = {
    "nlp": ["linear_algebra", "probability"],
    "cv": ["linear_algebra", "calculus"],
    "ml": ["linear_algebra", "probability", "calculus"],
}


def normalize_canonical_key(term: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", term.strip().lower()).strip("_")
    return cleaned or "unknown_term"


class TermAgent:
    """Builds adaptive 3-layer term cards and deduplicates prerequisites already known by the student."""

    def explain(self, req: TermExplainRequest) -> TermExplainResponse:
        display = req.term.strip()
        key = normalize_canonical_key(display)
        known = {p.strip().lower() for p in req.known_prereqs}

        if req.user_level == "UNDERGRAD":
            base_prereqs = _DOMAIN_PREREQS.get(req.paper_domain.lower(), ["linear_algebra"])
        elif req.user_level == "GRAD":
            base_prereqs = _DOMAIN_PREREQS.get(req.paper_domain.lower(), [])[:1]
        else:
            base_prereqs = []

        missing_prereqs = [p for p in base_prereqs if p.lower() not in known]

        intuition = f"可以把 {display} 理解为帮助模型聚焦关键信号的一种机制。"
        return TermExplainResponse(
            request_id=req.request_id,
            canonical_key=key,
            display_name=display,
            intuition_text=intuition[:80],
            standard_def=f"{display} 是 {req.paper_domain} 领域中的核心术语（标准定义占位）。",
            paper_context_def=f"在当前上下文句中，{display} 用于描述核心建模步骤。",
            prereq_tags=missing_prereqs,
            confidence=0.88,
        )
