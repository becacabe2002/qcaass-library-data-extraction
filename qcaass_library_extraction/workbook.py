"""Local XLSX output.

Ten sheets: a `libraries` summary, one sheet per codebook section (identity +
II-IX), and a `validation_errors` audit sheet. Flatten functions are pure
(LibraryRecord -> dict / list[dict]) and unit-testable in isolation.
"""

from __future__ import annotations

import os

import pandas as pd
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

from .schema import LibraryRecord

NR = "NR"

# Per-section field layout: (field_name, kind). ``kind`` is "multi" for
# multi-select wrappers (with ``selections``) and "single" for everything else
# (single-select coded / FreeText / YesNoNR).
SECTION_FIELDS: dict[str, list[tuple[str, str]]] = {
    "identity": [
        ("library_name", "single"),
        ("version_studied", "single"),
        ("source_repository", "single"),
        ("license", "single"),
    ],
    "classification": [
        ("library_role", "multi"),
        ("domain_application", "single"),
        ("problem_addressed", "multi"),
        ("target_user", "multi"),
    ],
    "implementation": [
        ("implementation_language", "single"),
        ("user_interface_language", "single"),
        ("key_dependencies", "single"),
        ("input_representation", "multi"),
        ("abstraction_level", "multi"),
    ],
    "ir_compilation": [
        ("provides_custom_ir", "single"),
        ("ir_structure", "multi"),
        ("ir_infrastructure", "multi"),
        ("ir_levels", "multi"),
        ("compilation_pipeline", "single"),
        ("optimization_techniques", "multi"),
        ("optimization_objectives", "multi"),
        ("synthesis_capabilities", "multi"),
    ],
    "qaas": [
        ("remote_hardware_submission", "single"),
        ("cloud_providers_supported", "multi"),
        ("authentication_mechanism", "multi"),
        ("communication_protocol", "multi"),
        ("job_lifecycle_support", "multi"),
        ("execution_mode", "multi"),
        ("results_representation", "single"),
    ],
    "interop": [
        ("framework_conversion", "single"),
        ("framework_interop", "multi"),
        ("ir_format_interop", "multi"),
        ("backend_agnosticism", "single"),
        ("vendor_lock_in_stance", "single"),
    ],
    "execution": [
        ("execution_targets", "multi"),
        ("simulator_backends", "multi"),
        ("hybrid_orchestration_support", "single"),
        ("orchestration_mechanism", "single"),
        ("parallelism_strategy", "multi"),
    ],
    "evaluation": [
        ("evaluation_method", "multi"),
        ("evaluation_platform", "multi"),
        ("baselines_compared", "single"),
        ("metrics_reported", "multi"),
        ("largest_circuit_reported", "single"),
        ("reproducibility_artifacts", "multi"),
    ],
    "limitations": [
        ("stated_trade_offs", "single"),
        ("acknowledged_limitations", "single"),
        ("scalability_boundary", "single"),
    ],
}


def _clean(value):
    """Strip control characters openpyxl refuses to write to a worksheet."""
    if isinstance(value, str):
        return ILLEGAL_CHARACTERS_RE.sub("", value)
    return value


def _render_multi(container) -> tuple[str, str, str]:
    """Multi-select -> ('v1 | v2', 'v1: q1 | v2: q2', 'v1: s1 | v2: s2').

    Empty selections render as NR (no evidence, no section).
    """
    sels = container.selections
    if not sels:
        return NR, "", ""
    values = " | ".join(sel.value for sel in sels)
    evidences = " | ".join(f"{sel.value}: {sel.evidence}" for sel in sels)
    sections = " | ".join(f"{sel.value}: {sel.section}" for sel in sels)
    return values, evidences, sections


def _render_single(field) -> tuple[str, str, str]:
    """Single-select coded / FreeText / YesNoNR -> (value, evidence, section)."""
    return field.value, field.evidence, field.section


def _is_nr(field, kind: str) -> bool:
    if kind == "multi":
        sels = field.selections
        return not sels or all(s.value == NR for s in sels)
    return field.value == NR


def flatten_library_row(r: LibraryRecord) -> dict:
    """Sheet 1 `libraries`: one row per paper with per-section NR counts."""
    row: dict = {
        "library_id": r.library_id,
        "source_path": r.source_path,
        "library_name": r.identity.library_name.value,
        "needs_review": r.needs_review,
    }
    for section, fields in SECTION_FIELDS.items():
        obj = getattr(r, section)
        nr = sum(1 for name, kind in fields if _is_nr(getattr(obj, name), kind))
        row[f"{section}_nr_count"] = nr
    return row


def flatten_section_row(r: LibraryRecord, section: str) -> dict:
    """One row per library for a given codebook section."""
    obj = getattr(r, section)
    row: dict = {
        "library_id": r.library_id,
        "library_name": r.identity.library_name.value,
    }
    for name, kind in SECTION_FIELDS[section]:
        field = getattr(obj, name)
        val, ev, sec = _render_multi(field) if kind == "multi" else _render_single(field)
        row[f"{name}_value"] = val
        row[f"{name}_evidence"] = ev
        row[f"{name}_section"] = sec
    return row


def flatten_error_rows(r: LibraryRecord) -> list[dict]:
    """`validation_errors` sheet: one row per failing quote/parse."""
    return [
        {
            "library_id": r.library_id,
            "field_path": e.get("field_path"),
            "value": str(e.get("value")),
            "quote": e.get("quote"),
            "reason": e.get("reason"),
        }
        for e in r.validation_errors
    ]


_LIBRARIES_COLUMNS = (
    ["library_id", "source_path", "library_name", "needs_review"]
    + [f"{s}_nr_count" for s in SECTION_FIELDS]
)
_SECTION_COLUMNS: dict[str, list[str]] = {
    section: (
        ["library_id", "library_name"]
        + [f"{name}_{suf}" for name, _ in fields for suf in ("value", "evidence", "section")]
    )
    for section, fields in SECTION_FIELDS.items()
}
_ERROR_COLUMNS = ["library_id", "field_path", "value", "quote", "reason"]


def _frame(rows: list[dict], columns: list[str]) -> pd.DataFrame:
    cleaned = [{k: _clean(v) for k, v in row.items()} for row in rows]
    return pd.DataFrame(cleaned, columns=columns)


def write_workbook(records: list[LibraryRecord], path: str) -> None:
    """Write the whole workbook once via an atomic temp-file swap."""
    lib_rows = [flatten_library_row(r) for r in records]
    section_rows = {
        s: [flatten_section_row(r, s) for r in records] for s in SECTION_FIELDS
    }
    err_rows: list[dict] = []
    for r in records:
        err_rows.extend(flatten_error_rows(r))

    tmp = path + ".tmp.xlsx"
    with pd.ExcelWriter(tmp, engine="openpyxl") as xw:
        _frame(lib_rows, _LIBRARIES_COLUMNS).to_excel(
            xw, sheet_name="libraries", index=False
        )
        for section in SECTION_FIELDS:
            _frame(section_rows[section], _SECTION_COLUMNS[section]).to_excel(
                xw, sheet_name=section, index=False
            )
        _frame(err_rows, _ERROR_COLUMNS).to_excel(
            xw, sheet_name="validation_errors", index=False
        )
    os.replace(tmp, path)  # atomic on POSIX, near-atomic on Windows
