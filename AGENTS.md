# AGENTS.md — ScreenLeak (Public Benchmark)

Public multi-modal PII redaction benchmark and GitHub Pages showcase (`screenpipe.github.io/screenleak`). Private full val sets, training code, and raw research live in `screenpipe/screenpipe-pii-bench`.

## Single Sources of Truth

- **Private upstream R&D & full val sets:** `screenpipe/screenpipe-pii-bench` (`benchmarks/frontier/`, `models/release-manifest.json`)
- **Production serving & pinned weights:** `screenpipe/privacy-filter`
- **Desktop Rust redactor:** `screenpipe/screenpipe` (`crates/screenpipe-redact/`)
- **Unified leaderboard generator:** `python scripts/build_unified_leaderboard.py`

## Rules for Every Change

1. **Synthetic data only — zero private paths or real PII.** Never commit `/Users/...` paths, real emails/secrets, or private user screenshots. Always pass `bash scripts/pre_oss_check.sh` with `0 errors`.
2. **Keep leaderboard column contracts intact.** `scripts/build_unified_leaderboard.py` parses ONLY the first Markdown table before the first `## ` heading in `text/results/leaderboard.md`, `image/results/leaderboard.md`, and `trace/results/leaderboard.md`, reading column 1 (`Adapter`) and column 2 (`Zero-leak %`). Never insert a `## ` heading above the headline table, and always re-run `python scripts/build_unified_leaderboard.py` after leaderboard edits.
3. **Fair frontier vision prompting.** Use `_vision_common.py`'s explicit named `{"x0", "y0", "x1", "y1", "label", "text"}` schema in `0..1000` normalized coordinates and `max_output_tokens >= 8192`. Avoid ambiguous `box_2d` arrays that transpose Gemini's native `[y0, x0, y1, x1]` order.
4. **CoreML EP configuration in `image/src/adapters/rfdetr.py`.** When CoreML is enabled on macOS, always pass `ModelFormat=MLProgram`, `MLComputeUnits=CPUAndGPU`, `RequireStaticInputShapes=1`, `EnableOnSubgraphs=1`, and `ModelCacheDirectory` (unconfigured default CoreML fragments 768px RF-DETR into 94 partitions and ~3.9 GB RSS).
5. **Direct API calls only for official leaderboard rows.** Never record benchmark numbers routed through a silent failover proxy. Profile local adapters in isolated subprocesses (`ru_maxrss` Peak RSS, CPU %, p50/p95 ms).
6. **Responsive docs figures.** Wrap wide benchmark PNGs in `docs/index.md` inside `<div class="figure-wide">...</div>` so mobile layouts never overflow horizontally.

## Pre-PR Verification Checklist

Run all four before pushing:
```bash
python scripts/build_unified_leaderboard.py
pytest -q
ruff check .
bash scripts/pre_oss_check.sh
```
**Done when:** all unit tests pass, `ruff check` reports 0 errors on touched files, `pre_oss_check.sh` reports 0 errors, and any new/updated chart PNG in `docs/assets/` has been visually inspected for clean typography and zero label overlap.
