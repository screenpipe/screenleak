# ScreenLeak — https://github.com/screenpipe/screenleak
# SPDX-License-Identifier: Apache-2.0
"""
build_unified_leaderboard.py — combine per-sub-bench leaderboards into one.

Reads:
    text/results/leaderboard.md   (existing format, parsed for adapter zero-leak)
    image/results/leaderboard.md  (existing format)
    trace/results/leaderboard.md  (built by trace/src/score.py)

Writes:
    results/unified_leaderboard.md

Output shape:
    | Model | Text zero-leak | Image zero-leak | Trace no-leak | Local? |

If a model is missing from a sub-bench, the cell is "—". This is expected
in v0 because the three sub-benches don't share an adapter taxonomy yet.

This script is intentionally simple: regex-parses markdown tables, no
brittle leaderboard schema. Easy to evolve later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

HEADER_RE = re.compile(r"^\|\s*Adapter\s*\|", re.IGNORECASE)
ROW_RE = re.compile(r"^\|\s*`?(?P<adapter>[^`|]+?)`?\s*\|\s*(?P<score>[\d.]+)%")


def parse_leaderboard(path: Path) -> dict[str, float]:
    """Return {adapter -> zero-leak %} from a sub-bench leaderboard markdown.

    Reads ONLY the first markdown table (the headline leaderboard). Per-category
    tables further down would otherwise overwrite the headline scores with their
    first-column percentage, which is wrong (e.g. trace's `claude` shows 96% in
    the headline but 0% in the first per-category cell).
    """
    if not path.exists():
        return {}
    rows: dict[str, float] = {}
    for line in path.read_text().splitlines():
        # New section header — stop parsing the headline table.
        if line.startswith("## "):
            break
        m = ROW_RE.match(line)
        if not m:
            continue
        adapter = m.group("adapter").strip()
        # Don't overwrite — first occurrence wins (same defensive guarantee).
        if adapter not in rows:
            rows[adapter] = float(m.group("score"))
    return rows


# Hint: which adapters are "local" vs API. Adjust as adapters are added.
LOCAL = {
    "regex", "regex_ocr", "presidio", "presidio_image",
    "opf_rs", "privacy_filter", "privacy_filter_ft",
    "privacy_filter_ft_v2", "privacy_filter_ft_v3",
    "privacy_filter_ft_v4", "privacy_filter_ft_v5",
    "gliner_pii", "gliner2_pii", "moondream", "gemma4", "pixtral", "llama4",
    "rfdetr", "rfdetr_1pass", "screenpipe_v61", "screenpipe_v53",
    "screenguard_vlm",
    "nym_mmbert_base", "nym_mmbert_small", "piiranha_v1", "distilbert_pii_en",
    "ocr_screenpipe_v61", "ocr_gliner2", "v45_phase3",
}

# Adapter name -> default model id. Reflects what runs when the adapter is
# invoked with no env override. Update when the adapter defaults change.
ADAPTER_MODELS = {
    "claude": "claude-opus-5-5 (image Dec '26) / claude-opus-4-7 (text/trace Jun '26)",
    "gpt5": "gpt-6.2-astra (Dec '26 text/image) / gpt-5.5 (Jun '26 trace)",
    "gpt_6_2_sol": "gpt-6.2-sol",
    "gpt_6_luna": "gpt-6-luna",
    "gemini": "gemini-4-neon (Dec '26 text/image) / gemini-3.1-pro (Jun '26 trace)",
    "gemini_3_8_flash": "gemini-3.8-flash",
    "gemini_flash_lite": "gemini-flash-lite-latest",
    "gemma_4_31b": "google/gemma-4-31b-it (open-weights)",
    "gemma_4_26b_a4b": "google/gemma-4-26b-a4b-it (open-weights MoE)",
    "screenpipe_v61": "screenpipe/pii-redactor v61_multilingual_sensitive_int8 (42.9 MB QInt8 ONNX, 0.76 ms)",
    "screenpipe_v53": "screenpipe/pii-redactor v53_multilingual_sensitive_int8 (42.9 MB QInt8 ONNX)",
    "opf_rs": "screenpipe/pii-redactor (1.4B MoE NER, fine-tune)",
    "privacy_filter": "openai/privacy-filter (1.5B / 50M-active, base)",
    "privacy_filter_ft_v2": "screenpipe/pii-redactor v2 (fine-tune)",
    "privacy_filter_ft_v3": "screenpipe/pii-redactor v3 (fine-tune)",
    "privacy_filter_ft_v6": "screenpipe/pii-redactor v6 (fine-tune)",
    "gliner2_pii": "fastino/gliner2-privacy-filter-PII-multi (Apache-2.0)",
    "gliner_pii": "urchade/gliner_multi_pii-v1",
    "nym_mmbert_base": "jhu-clsp/mmBERT-base PII (ModernBERT multilingual)",
    "nym_mmbert_small": "jhu-clsp/mmBERT-small PII ONNX (ModernBERT multilingual)",
    "piiranha_v1": "iiiorg/piiranha-v1-detect-personal-information (mDeBERTa-v3-base)",
    "distilbert_pii_en": "distilbert-base-cased-pii-en",
    "moondream": "vikhyatk/moondream2 (rev 2025-06-21)",
    "gemma4": "google/gemma-4-E2B-it",
    "screenguard_vlm": "jagrit/ScreenGuard-VLM-4B-v3 (Apache-2.0 Qwen3-VL-4B)",
    "regex": "(deterministic baseline, no model)",
    "regex_ocr": "Apple Vision OCR + 16 regex (deterministic baseline)",
    "presidio": "microsoft/presidio-analyzer (spaCy en_core_web_sm)",
    "presidio_image": "Apple Vision OCR + microsoft/presidio-analyzer",
    "ocr_screenpipe_v61": "Apple Vision OCR + screenpipe_v61 QInt8 ONNX",
    "ocr_gliner2": "Apple Vision OCR + fastino/gliner2-privacy-filter-PII-multi",
    "rfdetr": "screenpipe/rfdetr_v122a (RF-DETR-Nano 768x768 W16A32, 52.9 MB, 5-pass tiled)",
    "rfdetr_1pass": "screenpipe/rfdetr_v122a (RF-DETR-Nano 768x768 W16A32, 52.9 MB, 1-pass)",
    "gcp_dlp": "Google Cloud DLP / Sensitive Data Protection (cloud API)",
    "layered": "(stacked baseline)",
}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    p.add_argument("--out", type=Path, default=None)
    args = p.parse_args()

    out_path = args.out or (args.root / "results" / "unified_leaderboard.md")

    text_scores = parse_leaderboard(args.root / "text" / "results" / "leaderboard.md")
    image_scores = parse_leaderboard(args.root / "image" / "results" / "leaderboard.md")
    trace_scores = parse_leaderboard(args.root / "trace" / "results" / "leaderboard.md")

    all_adapters = sorted(
        set(text_scores) | set(image_scores) | set(trace_scores),
        key=lambda a: (
            -(trace_scores.get(a, -1)),  # rank trace winners first
            -(image_scores.get(a, -1)),
            -(text_scores.get(a, -1)),
        ),
    )

    lines = [
        "# ScreenLeak — Unified Leaderboard",
        "",
        "Higher is better across all three columns. \"—\" = adapter not run on that sub-bench. See per-sub-bench tables for CIs and per-category breakdowns.",
        "",
        "| Model | Text zero-leak | Image zero-leak | Trace no-leak | Local? |",
        "|---|---:|---:|---:|:---:|",
    ]
    for a in all_adapters:
        local = "✅" if a in LOCAL else "❌"
        t = f"{text_scores[a]:.1f}%" if a in text_scores else "—"
        i = f"{image_scores[a]:.1f}%" if a in image_scores else "—"
        tr = f"{trace_scores[a]:.1f}%" if a in trace_scores else "—"
        lines.append(f"| `{a}` | {t} | {i} | {tr} | {local} |")
    lines.append("")
    lines.append("## Adapter → model")
    lines.append("")
    lines.append("| Adapter | Model id |")
    lines.append("|---|---|")
    for a in all_adapters:
        model_id = ADAPTER_MODELS.get(a, "_unmapped — see adapter source_")
        lines.append(f"| `{a}` | `{model_id}` |")
    lines.append("")
    lines.append("_Per-sub-bench leaderboards: [text](../text/results/leaderboard.md), [image](../image/results/leaderboard.md), [trace](../trace/results/leaderboard.md)._")
    lines.append("")
    lines.append("_See [METHODOLOGY.md](../METHODOLOGY.md) for scoring rules and [LIMITATIONS.md](../LIMITATIONS.md) for caveats._")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines))
    print(f"unified leaderboard -> {out_path}")
    print(f"  text adapters:  {len(text_scores)}")
    print(f"  image adapters: {len(image_scores)}")
    print(f"  trace adapters: {len(trace_scores)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
