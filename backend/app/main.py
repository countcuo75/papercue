import base64
import json
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse

from app.schemas.models import (
    DiagramExplainRequest,
    DiagramExplainResponse,
    FormulaDeriveRequest,
    MindmapSuggestRequest,
    MindmapSuggestResponse,
    PaperParseRequest,
    PaperParseResponse,
    TermExplainRequest,
    TermExplainResponse,
)
from app.services.llm_adapter import MockLlmAdapter
from app.services.pdf_parser import parse_pdf_bytes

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


@app.post("/api/v1/papers/parse", response_model=PaperParseResponse)
def parse_paper(req: PaperParseRequest) -> PaperParseResponse:
    try:
        pdf_bytes = base64.b64decode(req.pdf_base64, validate=True)
        parsed = parse_pdf_bytes(pdf_bytes, filename=req.filename)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={
                "error_code": "INVALID_PDF",
                "message": str(exc),
                "retryable": False,
                "request_id": req.request_id,
            },
        ) from exc
    return PaperParseResponse(request_id=req.request_id, **parsed)
