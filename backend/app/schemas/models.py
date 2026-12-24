from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


class KnownSymbol(BaseModel):
    latex_symbol: str
    meaning: str
    shape_or_unit: Optional[str] = None


class FormulaDeriveRequest(BaseModel):
    request_id: str
    user_level: Literal["UNDERGRAD", "GRAD", "RESEARCHER"] = "UNDERGRAD"
    latex_raw: str
    image_base64: Optional[str] = None
    surrounding_text: str = Field(default="", max_length=1500)
    known_symbols: list[KnownSymbol] = Field(default_factory=list)
    verify_with_cas: bool = True


class DiagramExplainRequest(BaseModel):
    request_id: str
    figure_label: str
    caption_text: str = ""
    image_base64: str
    referenced_paragraphs: list[str] = Field(default_factory=list)
    user_level: Literal["UNDERGRAD", "GRAD", "RESEARCHER"] = "UNDERGRAD"


class DiagramRegion(BaseModel):
    step_order: int = Field(ge=1)
    label: str
    norm_bbox: list[float] = Field(min_length=4, max_length=4)
    role_summary: str
    io_spec: Optional[str] = None
    linked_keywords: list[str] = Field(default_factory=list)

    @field_validator("norm_bbox")
    @classmethod
    def validate_bbox(cls, v: list[float]) -> list[float]:
        x0, y0, x1, y1 = v
        if not (0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0):
            raise ValueError("norm_bbox must satisfy 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1")
        return v


class DiagramExplainResponse(BaseModel):
    request_id: str
    overview: str
    regions: list[DiagramRegion]
    playback_narration: list[str]


class TermExplainRequest(BaseModel):
    request_id: str
    term: str
    context_sentence: str
    paper_domain: str = "general"
    user_level: Literal["UNDERGRAD", "GRAD", "RESEARCHER"] = "UNDERGRAD"
    known_prereqs: list[str] = Field(default_factory=list)


class TermExplainResponse(BaseModel):
    request_id: str
    canonical_key: str
    display_name: str
    intuition_text: str = Field(max_length=160)
    standard_def: str
    paper_context_def: str
    prereq_tags: list[str]
    confidence: float = Field(ge=0.0, le=1.0)


class MindmapNodeInput(BaseModel):
    node_id: str
    dimension: Literal["PROBLEM", "METHOD", "ASSUMPTION_MATH", "EXPERIMENT_LIMIT", "CUSTOM"]
    title: str
    summary: str = ""


class MindmapSuggestRequest(BaseModel):
    request_id: str
    paper_id: str
    existing_nodes: list[MindmapNodeInput] = Field(default_factory=list)
    new_note_text: str
    anchor_type: Optional[Literal["TEXT", "FORMULA", "DIAGRAM", "TERM"]] = "TEXT"
    anchor_ref_id: Optional[str] = None
    source_page: Optional[int] = None
    other_paper_nodes: list[MindmapNodeInput] = Field(default_factory=list)


class MindmapSuggestedNode(BaseModel):
    dimension: Literal["PROBLEM", "METHOD", "ASSUMPTION_MATH", "EXPERIMENT_LIMIT", "CUSTOM"]
    title: str
    summary: str
    anchor_type: Optional[str] = None
    anchor_ref_id: Optional[str] = None
    source_page: Optional[int] = None


class MindmapSuggestedEdge(BaseModel):
    from_title: str
    to_title: str
    relation_type: Literal["CONTAINS", "DEPENDS_ON", "EXTENDS", "CONTRASTS", "CITES"]
    rationale: str
    is_cross_paper: bool = False


class MindmapSuggestResponse(BaseModel):
    request_id: str
    nodes: list[MindmapSuggestedNode]
    edges: list[MindmapSuggestedEdge]


class PaperParseRequest(BaseModel):
    request_id: str
    filename: str = "paper.pdf"
    pdf_base64: str


class PaperParsePage(BaseModel):
    page: int
    char_count: int
    text_preview: str


class PaperParseSymbol(BaseModel):
    latex_symbol: str
    meaning: str
    defined_page: int


class PaperParseDiagram(BaseModel):
    page: int
    figure_label: str
    caption_text: str


class PaperParseEquation(BaseModel):
    page: int
    equation_label: str
    snippet: str


class PaperParseResponse(BaseModel):
    request_id: str
    filename: str
    title: str
    sha256: str
    page_count: int
    pages: list[PaperParsePage]
    symbols: list[PaperParseSymbol]
    diagrams: list[PaperParseDiagram]
    equations: list[PaperParseEquation]
