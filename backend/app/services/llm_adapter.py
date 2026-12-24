from app.schemas.models import (
    DiagramExplainRequest,
    DiagramExplainResponse,
    FormulaDeriveRequest,
    MindmapSuggestRequest,
    MindmapSuggestResponse,
    TermExplainRequest,
    TermExplainResponse,
)
from app.services.diagram_agent import DiagramAgent
from app.services.formula_agent import FormulaAgent
from app.services.mindmap_agent import MindmapAgent
from app.services.term_agent import TermAgent


class MockLlmAdapter:
    """Deterministic coordinator wiring all T3-T6 agents for local dev and CI."""

    def __init__(self) -> None:
        self._formula_agent = FormulaAgent()
        self._diagram_agent = DiagramAgent()
        self._term_agent = TermAgent()
        self._mindmap_agent = MindmapAgent()

    def derive_formula_events(self, req: FormulaDeriveRequest) -> list[tuple[str, dict]]:
        return self._formula_agent.derive_events(req)

    def explain_diagram(self, req: DiagramExplainRequest) -> DiagramExplainResponse:
        return self._diagram_agent.explain(req)

    def explain_term(self, req: TermExplainRequest) -> TermExplainResponse:
        return self._term_agent.explain(req)

    def suggest_mindmap(self, req: MindmapSuggestRequest) -> MindmapSuggestResponse:
        return self._mindmap_agent.suggest(req)
