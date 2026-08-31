"""Batch driver.

Cross-document concurrency, per-document checkpoint + resume, failure
isolation, and an explicit rerun policy.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Iterable
from typing import TYPE_CHECKING

from .checkpoint import CheckpointStore
from .config import (
    DEFAULT_CONCURRENCY,
    DEFAULT_OUT_DIR,
    SHORT_DOC_TOKEN_THRESHOLD as _THRESH,
)
from .loader import (
    estimate_tokens,
    extract_text,
    library_id as compute_library_id,
)
from .normalize import canonicalize
from .state import ExtractionState

if TYPE_CHECKING:
    from .schema import LibraryRecord

logger = logging.getLogger(__name__)


def build_initial_state(library_id: str, source_doc_path: str) -> ExtractionState:
    return {
        "library_id": library_id,
        "source_doc_path": source_doc_path,
        "located_spans": {},
        "reanchor_dropped": [],
        "identity": None,
        "classification": None,
        "implementation": None,
        "ir_compilation": None,
        "qaas": None,
        "interop": None,
        "execution": None,
        "evaluation": None,
        "limitations": None,
        "parse_failures": {},
        "validation_errors": [],
        "validation_offsets": [],
        "categories_to_retry": [],
        "retry_counts": {},
        "record": None,
    }


def select_targets(
    doc_paths: Iterable[str], rerun, store: CheckpointStore
) -> list[tuple[str, str]]:
    """Apply the rerun policy, returning the ``(library_id, path)`` pairs to process.

    ``rerun`` is one of:
      - ``"resume"`` (default): skip docs that already have a checkpoint.
      - ``"all"``: reprocess everything; checkpoints are overwritten.
      - ``"status:failed"`` / ``"status:needs_review"``: reprocess only docs
        whose most recent manifest status matches.
      - an iterable of library_ids: reprocess only those.
    """
    pairs = [(compute_library_id(p), p) for p in doc_paths]

    if rerun == "all":
        return pairs
    if rerun == "resume" or rerun is None:
        return [(lib, p) for lib, p in pairs if not store.is_done(lib)]
    if isinstance(rerun, str) and rerun.startswith("status:"):
        want = rerun.split(":", 1)[1]
        last = store.last_status_by_id()
        return [(lib, p) for lib, p in pairs if last.get(lib) == want]
    # Explicit iterable of library_ids.
    wanted = set(rerun)
    return [(lib, p) for lib, p in pairs if lib in wanted]


async def _process_one(graph, lib: str, path: str, store: CheckpointStore) -> None:
    start = time.perf_counter()
    try:
        final = await graph.ainvoke(build_initial_state(lib, path))
    except Exception as exc:  # noqa: BLE001 - isolate one bad doc from the batch
        logger.exception("Graph failed for %s (%s)", lib, path)
        store.log(lib, path, "failed", error=repr(exc),
                  duration_s=time.perf_counter() - start)
        return

    record = final.get("record")
    if record is None:
        store.log(lib, path, "failed", error="no record produced",
                  duration_s=time.perf_counter() - start)
        return

    dropped = len(final.get("reanchor_dropped") or [])
    status = "needs_review" if record.needs_review else "done"
    store.save_record(record)  # checkpoint immediately; overwrites prior id
    store.log(lib, path, status, duration_s=time.perf_counter() - start,
              reanchor_dropped=dropped)
    if record.needs_review:
        logger.warning("%s needs_review (%d error(s))", lib,
                       len(record.validation_errors))
    if dropped:
        logger.warning("%s dropped %d span(s) at reanchor", lib, dropped)


async def run_corpus_async(
    doc_paths: list[str],
    out_path: str,
    *,
    concurrency: int = DEFAULT_CONCURRENCY,
    out_dir: str = DEFAULT_OUT_DIR,
    rerun="resume",
) -> "list[LibraryRecord]":
    from .graph import build_graph  # local: graph pulls in schema/prompts
    from .workbook import write_workbook

    graph = build_graph()
    store = CheckpointStore(out_dir)
    targets = select_targets(doc_paths, rerun, store)
    logger.info("Processing %d of %d doc(s) (rerun=%s, concurrency=%d)",
                len(targets), len(doc_paths), rerun, concurrency)

    sem = asyncio.Semaphore(concurrency)

    async def worker(lib: str, path: str) -> None:
        async with sem:
            logger.info("Extracting %s (%s)", lib, path)
            await _process_one(graph, lib, path, store)

    await asyncio.gather(*(worker(lib, p) for lib, p in targets))

    records = store.load_all_records()  # rebuild from every checkpoint on disk
    write_workbook(records, out_path)
    logger.info("Wrote %d record(s) to %s", len(records), out_path)
    return records


def estimate_corpus(doc_paths: list[str]) -> dict:
    total_tokens = 0
    long_docs = 0
    failed = 0
    for p in doc_paths:
        try:
            tokens = estimate_tokens(canonicalize(extract_text(p)))
        except Exception:  # noqa: BLE001
            failed += 1
            continue
        total_tokens += tokens
        if tokens > _THRESH:
            long_docs += 1

    n = len(doc_paths) - failed
    return {
        "documents": len(doc_paths),
        "readable": n,
        "unreadable": failed,
        "long_docs": long_docs,
        "total_input_tokens": total_tokens,
        "min_flash_calls": long_docs,
        "min_strong_calls": n,
        "min_total_calls": long_docs + n,
    }


def format_estimate(est: dict) -> str:
    return (
        f"Documents: {est['documents']} "
        f"({est['readable']} readable, {est['unreadable']} unreadable)\n"
        f"Long docs (use locate): {est['long_docs']}\n"
        f"Total input tokens (approx): {est['total_input_tokens']:,}\n"
        f"Min model calls: {est['min_total_calls']} "
        f"({est['min_flash_calls']} flash + {est['min_strong_calls']} strong), "
        "plus fallback/retry on any failures."
    )


def run_corpus(
    doc_paths: list[str],
    out_path: str,
    *,
    concurrency: int = DEFAULT_CONCURRENCY,
    out_dir: str = DEFAULT_OUT_DIR,
    rerun="resume",
) -> "list[LibraryRecord]":
    """Synchronous entry point wrapping the async driver."""
    return asyncio.run(
        run_corpus_async(
            doc_paths, out_path,
            concurrency=concurrency, out_dir=out_dir, rerun=rerun,
        )
    )
