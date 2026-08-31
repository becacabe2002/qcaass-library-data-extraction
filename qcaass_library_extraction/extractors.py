from __future__ import annotations

from .config import CATEGORIES, get_strong_model
from .prompts import (
    CATEGORY_INSTRUCTIONS,
    MERGED_INSTRUCTION,
    STRICT_RETRY_SUFFIX,
    STRONG_SYSTEM_GUARDRAILS,
)
from .schema import (
    ClassificationSection,
    EvaluationSection,
    ExecutionSection,
    FullExtraction,
    IdentitySection,
    ImplementationSection,
    InteropSection,
    IrCompilationSection,
    LimitationsSection,
    QaasSection,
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


def _spans_text(state: ExtractionState, category: str) -> str:
    spans = state.get("located_spans", {}).get(category, [])
    return "\n\n".join(spans)


def _merged_spans_text(state: ExtractionState) -> str:
    located = state.get("located_spans", {}) or {}
    seen: set[str] = set()
    ordered: list[str] = []
    for cat in CATEGORIES:
        for span in located.get(cat, []):
            if span not in seen:
                seen.add(span)
                ordered.append(span)
    return "\n\n".join(ordered)


def _is_retry(state: ExtractionState, category: str) -> bool:
    return (state.get("retry_counts") or {}).get(category, 0) > 0


def _run_structured(model_cls, instruction: str, spans: str, retry: bool):
    system = STRONG_SYSTEM_GUARDRAILS + "\n\n" + instruction
    if retry:
        system += STRICT_RETRY_SUFFIX
    llm = get_strong_model().with_structured_output(model_cls)
    user = f"Spans:\n\n{spans}" if spans else "Spans:\n\n(none provided)"
    result = llm.invoke(
        [{"role": "system", "content": system}, {"role": "user", "content": user}]
    )
    if result is None:
        raise ValueError("structured output returned None")
    return result


def extract_merged(state: ExtractionState) -> dict:
    """One structured-output call returns the whole record."""
    spans = _merged_spans_text(state)
    try:
        res: FullExtraction = _run_structured(
            FullExtraction, MERGED_INSTRUCTION, spans, retry=False
        )
        return {
            "identity": res.identity,
            "classification": res.classification,
            "implementation": res.implementation,
            "ir_compilation": res.ir_compilation,
            "qaas": res.qaas,
            "interop": res.interop,
            "execution": res.execution,
            "evaluation": res.evaluation,
            "limitations": res.limitations,
            "parse_failures": {cat: "" for cat in CATEGORIES},
        }
    except Exception as exc:
        return {
            "identity": empty_identity(),
            "classification": empty_classification(),
            "implementation": empty_implementation(),
            "ir_compilation": empty_ir_compilation(),
            "qaas": empty_qaas(),
            "interop": empty_interop(),
            "execution": empty_execution(),
            "evaluation": empty_evaluation(),
            "limitations": empty_limitations(),
            "parse_failures": {cat: str(exc) for cat in CATEGORIES},
        }


def extract_identity(state: ExtractionState) -> dict:
    try:
        res = _run_structured(
            IdentitySection, CATEGORY_INSTRUCTIONS["identity"],
            _spans_text(state, "identity"), _is_retry(state, "identity"),
        )
        return {"identity": res, "parse_failures": {"identity": ""}}
    except Exception as exc:
        return {"identity": empty_identity(), "parse_failures": {"identity": str(exc)}}


def extract_classification(state: ExtractionState) -> dict:
    try:
        res = _run_structured(
            ClassificationSection, CATEGORY_INSTRUCTIONS["classification"],
            _spans_text(state, "classification"), _is_retry(state, "classification"),
        )
        return {"classification": res, "parse_failures": {"classification": ""}}
    except Exception as exc:
        return {"classification": empty_classification(),
                "parse_failures": {"classification": str(exc)}}


def extract_implementation(state: ExtractionState) -> dict:
    try:
        res = _run_structured(
            ImplementationSection, CATEGORY_INSTRUCTIONS["implementation"],
            _spans_text(state, "implementation"), _is_retry(state, "implementation"),
        )
        return {"implementation": res, "parse_failures": {"implementation": ""}}
    except Exception as exc:
        return {"implementation": empty_implementation(),
                "parse_failures": {"implementation": str(exc)}}


def extract_ir_compilation(state: ExtractionState) -> dict:
    try:
        res = _run_structured(
            IrCompilationSection, CATEGORY_INSTRUCTIONS["ir_compilation"],
            _spans_text(state, "ir_compilation"), _is_retry(state, "ir_compilation"),
        )
        return {"ir_compilation": res, "parse_failures": {"ir_compilation": ""}}
    except Exception as exc:
        return {"ir_compilation": empty_ir_compilation(),
                "parse_failures": {"ir_compilation": str(exc)}}


def extract_qaas(state: ExtractionState) -> dict:
    try:
        res = _run_structured(
            QaasSection, CATEGORY_INSTRUCTIONS["qaas"],
            _spans_text(state, "qaas"), _is_retry(state, "qaas"),
        )
        return {"qaas": res, "parse_failures": {"qaas": ""}}
    except Exception as exc:
        return {"qaas": empty_qaas(), "parse_failures": {"qaas": str(exc)}}


def extract_interop(state: ExtractionState) -> dict:
    try:
        res = _run_structured(
            InteropSection, CATEGORY_INSTRUCTIONS["interop"],
            _spans_text(state, "interop"), _is_retry(state, "interop"),
        )
        return {"interop": res, "parse_failures": {"interop": ""}}
    except Exception as exc:
        return {"interop": empty_interop(), "parse_failures": {"interop": str(exc)}}


def extract_execution(state: ExtractionState) -> dict:
    try:
        res = _run_structured(
            ExecutionSection, CATEGORY_INSTRUCTIONS["execution"],
            _spans_text(state, "execution"), _is_retry(state, "execution"),
        )
        return {"execution": res, "parse_failures": {"execution": ""}}
    except Exception as exc:
        return {"execution": empty_execution(),
                "parse_failures": {"execution": str(exc)}}


def extract_evaluation(state: ExtractionState) -> dict:
    try:
        res = _run_structured(
            EvaluationSection, CATEGORY_INSTRUCTIONS["evaluation"],
            _spans_text(state, "evaluation"), _is_retry(state, "evaluation"),
        )
        return {"evaluation": res, "parse_failures": {"evaluation": ""}}
    except Exception as exc:
        return {"evaluation": empty_evaluation(),
                "parse_failures": {"evaluation": str(exc)}}


def extract_limitations(state: ExtractionState) -> dict:
    try:
        res = _run_structured(
            LimitationsSection, CATEGORY_INSTRUCTIONS["limitations"],
            _spans_text(state, "limitations"), _is_retry(state, "limitations"),
        )
        return {"limitations": res, "parse_failures": {"limitations": ""}}
    except Exception as exc:
        return {"limitations": empty_limitations(),
                "parse_failures": {"limitations": str(exc)}}


# for retry router. identity has an extractor even though it's evidence-free,
# so a merged-parse failure on identity can still recover via focused re-run.
CATEGORY_TO_NODE = {
    "identity":       "extract_identity",
    "classification": "extract_classification",
    "implementation": "extract_implementation",
    "ir_compilation": "extract_ir_compilation",
    "qaas":           "extract_qaas",
    "interop":        "extract_interop",
    "execution":      "extract_execution",
    "evaluation":     "extract_evaluation",
    "limitations":    "extract_limitations",
}
