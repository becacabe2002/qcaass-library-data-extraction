from __future__ import annotations

import ast
import json
import logging

from rapidfuzz import fuzz, process
from .config import CATEGORIES, REANCHOR_THRESHOLD, get_flash_model
from .prompts import LOCATE_PROMPT
from .state import ExtractionState

logger = logging.getLogger(__name__)

def _extract_json_object(text: str) -> str:
    """
    Strip markdown fences around the JSON returned by model
    """
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip("` \n")
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text

def _loads_lenient(candidate: str):
    """
    Gemini models sometimes return ``{'design': [...]}``, which is not a valid JSON (double quotes)
    """
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        return ast.literal_eval(candidate)

def _content_to_text(content) -> str:
    """
    Flatten a chat msg's content to plain text, since some providers don't return standard ``str`` type on LangChain
    """
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        ]
        return "".join(parts)
    return str(content)

def _parse_located(content: str) -> dict[str, list[str]]:
    """
    Iterates categories and pull each key from parsed dict, forces a bare string value to a single-element list,
    drops empty entries, guarantees the returned dict has every category as a key
    """
    candidate = _extract_json_object(content)
    try:
        data = _loads_lenient(candidate)
        if not isinstance(data, dict):
            raise ValueError(f"A JSON object expected in model output, got {type(data).__name__}")
    except (json.JSONDecodeError, ValueError, SyntaxError) as exc:
        logger.warning(
            "locate: failed to parse flash output (%s); raw length=%d chars",
            exc, len(content),
        )
        return {cat: [] for cat in CATEGORIES}

    out: dict[str, list[str]] = {}
    for cat in CATEGORIES:
        vals = data.get(cat, [])
        if isinstance(vals, str):
            vals = [vals]
        out[cat] = [str(v) for v in vals if str(v).strip()]
    return out

def locate_spans(state: ExtractionState) -> dict:
    """
    Locate spans for categories from raw text
    """
    model = get_flash_model()
    msg = model.invoke(
        [
            {"role": "system", "content": LOCATE_PROMPT},
            {"role": "user", "content": state["raw_text"]},
        ]   
    )

    content = _content_to_text(msg.content)
    located = _parse_located(content)
    logger.info(
        "locate: snippets per category %s",
        {cat: len(v) for cat, v in located.items()},
    )
    return {"located_spans": located}

def reanchor(state: ExtractionState) -> dict:
    """
    Validate if model rewrite the evidence or not
    """
    raw_paras = state["raw_paragraphs"]
    fixed: dict[str, list[str]] = {}
    dropped: list[str] = []
    for cat, paras in state["located_spans"].items():
        keep: list[str] = []
        for p in paras:
            match = process.extractOne(p, raw_paras, scorer=fuzz.partial_ratio)
            if match and match[1] >= REANCHOR_THRESHOLD:
                canonical = raw_paras[match[2]]
                if canonical not in keep:
                    keep.append(canonical)
            else:
                dropped.append(p)
        fixed[cat] = keep
        logger.info(
            "reanchor[%s]: kept %d, dropped %d", cat, len(keep), len(paras) - len(keep)
        )
    return {"located_spans": fixed, "reanchor_dropped": dropped}