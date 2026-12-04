# Image-PII Bench — Leaderboard

Sorted by **per-image zero-leak** at IoU ≥ 0.3. Zero-leak = fraction of PII-bearing images where the redactor caught EVERY gold region (with a label that maps to the gold's). 95% Wilson confidence interval shown (n=190 PII-bearing images).

> **Note (2026-12-04):** Production Screenpipe Privacy Filter v5 (`rfdetr_v122a` + `pii_role_fusion_v4`, 36.8 MB combined gzipped, zero OCR, [`screenpipe/privacy-filter#22`](https://github.com/screenpipe/privacy-filter/pull/22)) cuts unseen real-desktop leaks by **22%** vs `rfdetr_v54` (`48.4% -> 37.6%` at 0.30 on the 428-span sealed real-screen benchmark) with 0 negative-frame FPs under secrets-only at 0.50. Frontier vision rows below (`gemini`, `gpt5`, `claude`) are May 2026 snapshots (`gemini-3.1-pro-preview`, `gpt-5.5`, `claude-opus-4-7`).
>
> **Note (2026-06-01):** the published ScreenLeak headline uses **`rfdetr_v11`** (realworld-augmented RF-DETR-Nano, 512×512): **98.9% zero-leak** (96.2–99.7%), 0.0% oversmash, 0.984 macro-F1, 0.991 micro-F1, ~120 ms p50. The `rfdetr` row below is the in-repo default checkpoint **v8** (320×320), kept for out-of-the-box reproduction until newer weights are mirrored to HuggingFace. See [`CHANGELOG.md`](../../CHANGELOG.md).

| Adapter | Zero-leak (95% CI) | Oversmash | Macro-F1 | Micro-F1 | p50 (ms) | p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| `rfdetr` | 95.3% (91.2%–97.5%) | 0.0% | 0.871 | 0.970 | 285 | 432 |
| `gemini` | 4.2% (2.1%–8.1%) | 9.7% | 0.038 | 0.034 | 6988 | 19836 |
| `gpt5` | 3.2% (1.5%–6.7%) | 22.6% | 0.093 | 0.136 | 39534 | 45623 |
| `regex_ocr` | 2.6% (1.1%–6.0%) | 3.2% | 0.318 | 0.400 | 369 | 547 |
| `gcp_dlp` | 2.6% (1.1%–6.0%) | 19.4% | 0.218 | 0.343 | 413 | 612 |
| `claude` | 2.1% (0.8%–5.3%) | 35.5% | 0.100 | 0.153 | 7417 | 11469 |
| `presidio_image` | 0.5% (0.1%–2.9%) | 48.4% | 0.190 | 0.269 | 377 | 548 |

**Statistical note:** Claude, GPT-5.5, Google Cloud DLP, and `regex_ocr` have substantially overlapping CIs — they are statistically indistinguishable on n=190. Only RF-DETR's lower CI bound (91.2%) decisively separates from every other adapter.

## Per-category recall

| Adapter | private_address | private_channel | private_company | private_date | private_email | private_handle | private_id | private_person | private_phone | private_repo | private_url | secret |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `rfdetr` | 1.00 | 1.00 | 0.99 | 0.00 | 0.99 | 0.00 | 0.00 | 0.98 | 0.97 | 1.00 | 1.00 | 0.99 |
| `gemini` | 0.08 | 0.00 | 0.08 | 0.00 | 0.04 | 0.00 | 0.00 | 0.03 | 0.14 | 0.02 | 0.02 | 0.02 |
| `gpt5` | 0.00 | 0.08 | 0.11 | 0.00 | 0.15 | 0.00 | 0.00 | 0.10 | 0.17 | 0.00 | 0.05 | 0.02 |
| `regex_ocr` | 0.00 | 0.00 | 0.00 | 0.00 | 0.92 | 0.00 | 0.00 | 0.00 | 0.92 | 0.00 | 0.24 | 0.51 |
| `gcp_dlp` | 0.17 | 0.00 | 0.00 | 0.00 | 0.96 | 0.00 | 0.00 | 0.63 | 0.31 | 0.00 | 0.89 | 0.11 |
| `claude` | 0.00 | 0.00 | 0.43 | 0.00 | 0.14 | 0.00 | 0.00 | 0.15 | 0.17 | 0.12 | 0.09 | 0.37 |
| `presidio_image` | 0.00 | 0.00 | 0.00 | 0.00 | 0.88 | 0.00 | 0.00 | 0.33 | 0.75 | 0.00 | 0.79 | 0.00 |

## Per-template zero-leak

| Adapter | arc_tabs | calendar_event | confluence_page | cursor_workspace | github_pr | onepassword_vault | outlook_inbox | slack_channel | terminal_session |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `rfdetr` | 1.00 | 0.62 | 1.00 | 0.94 | 1.00 | 1.00 | 0.97 | 0.97 | 1.00 |
| `gemini` | 0.00 | 0.06 | 0.30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 |
| `gpt5` | 0.00 | 0.00 | 0.30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `regex_ocr` | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.12 |
| `gcp_dlp` | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.12 |
| `claude` | 0.00 | 0.06 | 0.00 | 0.06 | 0.00 | 0.00 | 0.00 | 0.00 | 0.05 |
| `presidio_image` | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 |

_Bench size: 190 PII-bearing images, 31 negatives. IoU threshold = 0.3._
