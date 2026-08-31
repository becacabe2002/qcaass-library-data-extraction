"""Deterministic quote-fidelity validator.

Pure Python, no model calls. Recomputes ``validation_errors`` from scratch
each pass (overwrite, never accumulate).
"""

from __future__ import annotations

from .config import MAX_RETRIES_PER_CATEGORY, MIN_QUOTE_WORDS
from .normalize import match_key, word_count
from .state import ExtractionState

NR = "NR"

# Sections whose fields carry evidence quotes. `identity` is intentionally
# excluded — bibliographic name/version/repo/license are free text with no evidence protocol.
_EVIDENCE_SECTIONS = (
    "classification", "implementation", "ir_compilation", "qaas",
    "interop", "execution", "evaluation", "limitations",
)


class EvidenceField:
    """One (field_path, value, quote, category) tuple awaiting validation."""

    __slots__ = ("field_path", "value", "quote", "category", "coded")

    def __init__(self, field_path, value, quote, category, coded=True):
        self.field_path = field_path
        self.value = value
        self.quote = quote
        self.category = category
        self.coded = coded  # coded values may legitimately be "NR" with no quote


def _walk_section(fields: list[EvidenceField], section: str, obj) -> None:
    """Flatten one section's Pydantic model into EvidenceField tuples.

    Uses structural inspection so new fields land automatically:
      - MultiCode wrappers carry a ``selections`` list -> one field per pick.
      - Every other coded/free-text wrapper carries ``value`` + ``evidence``.
    """
    if obj is None:
        return
    for name, val in obj:  # Pydantic BaseModel.__iter__ yields (name, value)
        if hasattr(val, "selections"):
            for i, sel in enumerate(val.selections):
                fields.append(EvidenceField(
                    f"{section}.{name}[{i}]",
                    sel.value, sel.evidence, section,
                ))
        elif hasattr(val, "value") and hasattr(val, "evidence"):
            fields.append(EvidenceField(
                f"{section}.{name}", val.value, val.evidence, section,
            ))


def collect_evidence_fields(state: ExtractionState) -> list[EvidenceField]:
    """Flatten every coded/evidence-bearing field across section outputs."""
    fields: list[EvidenceField] = []
    for section in _EVIDENCE_SECTIONS:
        _walk_section(fields, section, state.get(section))
    return fields


def check_quote(quote: str, source_key: str) -> tuple[bool, str, int]:
    """Return (ok, reason, offset). offset is -1 when not matched."""
    if word_count(quote) < MIN_QUOTE_WORDS:
        return False, f"quote shorter than {MIN_QUOTE_WORDS} words", -1
    key = match_key(quote)
    offset = source_key.find(key)
    if offset == -1:
        return False, "quote not found verbatim in source", -1
    return True, "", offset


def validate(state: ExtractionState) -> dict:
    """Validate node: recompute errors, decide retries, increment budget."""
    raw_text = state.get("raw_text", "")
    source_key = match_key(raw_text)

    fields = collect_evidence_fields(state)

    errors: list[dict] = []
    offsets: list[dict] = []
    errored_categories: set[str] = set()

    for f in fields:
        # Legitimate empty: coded value set to "NR" with no quote.
        if not f.quote:
            if f.coded and f.value == NR:
                continue
            errors.append({
                "field_path": f.field_path,
                "value": f.value,
                "quote": "",
                "reason": "coded value carries no evidence quote",
            })
            errored_categories.add(f.category)
            continue

        ok, reason, offset = check_quote(f.quote, source_key)
        if ok:
            offsets.append({
                "field_path": f.field_path,
                "offset": offset,
                "length": len(match_key(f.quote)),
            })
        else:
            errors.append({
                "field_path": f.field_path,
                "value": f.value,
                "quote": f.quote,
                "reason": reason,
            })
            errored_categories.add(f.category)

    # Fail loud on a totally starved extraction: if every category was left
    # empty after reanchor the strong model ran on zero input, and "NR"
    # everywhere is an artifact, not a finding. Flag for review; do not
    # route a (useless) retry.
    located = state.get("located_spans")
    if located and all(not spans for spans in located.values()):
        errors.append({
            "field_path": "located_spans",
            "value": None,
            "quote": "",
            "reason": "all located spans empty after reanchor; extraction ran on zero input",
        })

    # Parse failures (non-empty reason) count as errored categories too.
    for cat, reason in (state.get("parse_failures") or {}).items():
        if reason:
            errors.append({
                "field_path": cat,
                "value": None,
                "quote": "",
                "reason": f"parse failure: {reason}",
            })
            errored_categories.add(cat)

    # Decide which categories to retry and burn one unit of budget for each.
    retry_counts = dict(state.get("retry_counts") or {})
    to_retry: list[str] = []
    for cat in sorted(errored_categories):
        if retry_counts.get(cat, 0) < MAX_RETRIES_PER_CATEGORY:
            retry_counts[cat] = retry_counts.get(cat, 0) + 1
            to_retry.append(cat)

    return {
        "validation_errors": errors,
        "validation_offsets": offsets,
        "categories_to_retry": to_retry,
        "retry_counts": retry_counts,
    }
