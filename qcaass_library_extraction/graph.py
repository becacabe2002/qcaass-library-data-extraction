"""LangGraph wiring.

Shape: START -> load_doc -> [locate_spans -> reanchor]? -> extract_merged
       -> validate -> {fallback nodes | assemble} -> validate -> ... -> END.
"""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .config import SHORT_DOC_TOKEN_THRESHOLD
from .extractors import (
    CATEGORY_TO_NODE,
    extract_classification,
    extract_evaluation,
    extract_execution,
    extract_identity,
    extract_implementation,
    extract_interop,
    extract_ir_compilation,
    extract_limitations,
    extract_merged,
    extract_qaas,
)
from .loader import load_doc
from .locate import locate_spans, reanchor
from .schema import (
    LibraryRecord,
    empty_classification,
    empty_evaluation,
    empty_execution,
    empty_identity,
    empty_implementation,
    empty_interop,
    empty_ir_compilation,
    empty_limitations,
    empty_qaas,
)
from .state import ExtractionState
from .validate import validate


def assemble(state: ExtractionState) -> dict:
    """Terminal node: fold state into a LibraryRecord for persistence."""
    errors = state.get("validation_errors") or []
    record = LibraryRecord(
        library_id=state["library_id"],
        source_path=state["source_doc_path"],
        identity=state.get("identity") or empty_identity(),
        classification=state.get("classification") or empty_classification(),
        implementation=state.get("implementation") or empty_implementation(),
        ir_compilation=state.get("ir_compilation") or empty_ir_compilation(),
        qaas=state.get("qaas") or empty_qaas(),
        interop=state.get("interop") or empty_interop(),
        execution=state.get("execution") or empty_execution(),
        evaluation=state.get("evaluation") or empty_evaluation(),
        limitations=state.get("limitations") or empty_limitations(),
        needs_review=bool(errors),
        validation_errors=errors,
        parse_failures=state.get("parse_failures") or {},
        retry_counts=state.get("retry_counts") or {},
        reanchor_dropped=len(state.get("reanchor_dropped") or []),
    )
    return {"record": record}


EXTRACTOR_NODES = [
    "extract_identity",
    "extract_classification",
    "extract_implementation",
    "extract_ir_compilation",
    "extract_qaas",
    "extract_interop",
    "extract_execution",
    "extract_evaluation",
    "extract_limitations",
]


def route_after_load(state: ExtractionState):
    if state["token_count"] > SHORT_DOC_TOKEN_THRESHOLD:
        return "locate_spans"
    return "extract_merged"


def route_after_validate(state: ExtractionState):
    to_retry = state.get("categories_to_retry") or []
    nodes = sorted({CATEGORY_TO_NODE[c] for c in to_retry if c in CATEGORY_TO_NODE})
    return nodes or ["assemble"]


def build_graph():
    g = StateGraph(ExtractionState)

    g.add_node("load_doc", load_doc)
    g.add_node("locate_spans", locate_spans)
    g.add_node("reanchor", reanchor)
    g.add_node("extract_merged", extract_merged)
    g.add_node("extract_identity", extract_identity)
    g.add_node("extract_classification", extract_classification)
    g.add_node("extract_implementation", extract_implementation)
    g.add_node("extract_ir_compilation", extract_ir_compilation)
    g.add_node("extract_qaas", extract_qaas)
    g.add_node("extract_interop", extract_interop)
    g.add_node("extract_execution", extract_execution)
    g.add_node("extract_evaluation", extract_evaluation)
    g.add_node("extract_limitations", extract_limitations)
    g.add_node("validate", validate)
    g.add_node("assemble", assemble)

    g.add_edge(START, "load_doc")
    g.add_conditional_edges(
        "load_doc", route_after_load, ["locate_spans", "extract_merged"]
    )
    g.add_edge("locate_spans", "reanchor")
    g.add_edge("reanchor", "extract_merged")
    g.add_edge("extract_merged", "validate")
    for node in EXTRACTOR_NODES:
        g.add_edge(node, "validate")
    g.add_conditional_edges(
        "validate", route_after_validate, [*EXTRACTOR_NODES, "assemble"]
    )
    g.add_edge("assemble", END)

    return g.compile()
