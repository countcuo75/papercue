import json
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from app.schemas.models import (
    DiagramExplainRequest,
    DiagramExplainResponse,
    FormulaDeriveRequest,
    MindmapSuggestRequest,
    MindmapSuggestResponse,
    TermExplainRequest,
    TermExplainResponse,
)
from app.services.llm_adapter import MockLlmAdapter

app = FastAPI(title="PaperCue Backend API", version="0.1.0")
adapter = MockLlmAdapter()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "mode": "mock"}


def _format_sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.post("/api/v1/formulas/derive")
async def derive_formula(req: FormulaDeriveRequest) -> StreamingResponse:
    async def event_stream() -> AsyncGenerator[str, None]:
        for event_name, payload in adapter.derive_formula_events(req):
            yield _format_sse(event_name, payload)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.post("/api/v1/diagrams/explain", response_model=DiagramExplainResponse)
def explain_diagram(req: DiagramExplainRequest) -> DiagramExplainResponse:
    return adapter.explain_diagram(req)


@app.post("/api/v1/terms/explain", response_model=TermExplainResponse)
def explain_term(req: TermExplainRequest) -> TermExplainResponse:
    return adapter.explain_term(req)


@app.post("/api/v1/mindmap/suggest", response_model=MindmapSuggestResponse)
def suggest_mindmap(req: MindmapSuggestRequest) -> MindmapSuggestResponse:
    return adapter.suggest_mindmap(req)
