"""LangGraph state for the library-extraction pipeline."""

from __future__ import annotations

from typing import Annotated, TypedDict

from .schema import (
    ClassificationSection,
    EvaluationSection,
    ExecutionSection,
    IdentitySection,
    ImplementationSection,
    InteropSection,
    IrCompilationSection,
    LibraryRecord,
    LimitationsSection,
    QaasSection,
)


def merge_dicts(left: dict, right: dict) -> dict:
    """Reducer for keys written concurrently by distinct fan-out branches."""
    return {**left, **right}


class ExtractionState(TypedDict, total=False):
    library_id: str
    source_doc_path: str
    raw_text: str
    raw_paragraphs: list[str]
    token_count: int

    located_spans: dict[str, list[str]]
    reanchor_dropped: list[str]

    # Per-category extraction outputs (distinct keys -> no reducer needed)
    identity: IdentitySection | None
    classification: ClassificationSection | None
    implementation: ImplementationSection | None
    ir_compilation: IrCompilationSection | None
    qaas: QaasSection | None
    interop: InteropSection | None
    execution: ExecutionSection | None
    evaluation: EvaluationSection | None
    limitations: LimitationsSection | None

    parse_failures: Annotated[dict[str, str], merge_dicts]

    validation_errors: list[dict]
    validation_offsets: list[dict]
    categories_to_retry: list[str]
    retry_counts: dict[str, int]

    record: LibraryRecord | None
