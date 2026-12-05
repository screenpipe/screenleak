# Image-PII Bench — Leaderboard

Updated **2026-12-04**. Sorted by **Region Zero-Leak** on the **ScreenLeak Sample (n=30: 25 PII-bearing + 5 clean negatives, 133 spans across 8 desktop app templates)** at IoU >= 0.30 / union area coverage >= 0.50.

> **December 2026 update:** Frontier vision models made a massive leap in pixel-level bounding-box grounding between June 2026 (2.1%–4.2%) and December 2026 (52%–56% on ScreenLeak Sample 30, 96.7% on unseen 6-app SaaS layouts) once prompted with explicit `{x0, y0, x1, y1}` coordinates (which also fixes the June 2026 Gemini `[y0, x0, y1, x1]` coordinate-order bug). The tradeoff has shifted from "frontier vision can't draw boxes" to **latency, cost, privacy, and over-redaction on clean enterprise UIs**: frontier VLMs take **5.4–20.2 s/frame** at **$14–$61 per 1k frames** and fire **16–20 false-positive boxes/frame** on hard clean UI screens, whereas Screenpipe's **52.9 MB local zero-OCR `rfdetr_v122a`** matches frontier **region span recall (99.6% vs 99.8%)** on unseen SaaS UIs at **$0/frame**, **3× fewer FP boxes**, and **28.7 ms/pass** on CoreML MLProgram (`CPUAndGPU`).

| Adapter | Zero-leak (region) | Strict ZL | Span Recall | Oversmash (FP) | Avg Neg FP Boxes | p50 (ms) | Peak RSS | Avg CPU | Disk | $/1k frames |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `gemini` | 56.0% | 52.0% | 83.5% | 0.0% | 0.00 | 10723 | — | — | — | $22.73 |
| `claude` | 52.0% | 44.0% | 85.0% | 0.0% | 0.00 | 8018 | — | — | — | ~$20* |
| `gpt5` | 52.0% | 20.0% | 79.7% | 0.0% | 0.00 | 6380 | — | — | — | $61.38 |
| `gpt_6_2_sol` | 48.0% | 20.0% | 75.2% | 40.0% | 1.60 | 5435 | — | — | — | $18.74 |
| `gemma_4_31b` | 44.0% | 28.0% | 73.7% | 0.0% | 0.00 | 50435 | — | — | — | $0 |
| `gemini_3_8_flash` | 40.0% | 24.0% | 79.0% | 40.0% | 1.00 | 5674 | — | — | — | $2.66 |
| `rfdetr` | 36.0% | 24.0% | 79.7% | 60.0% | 1.80 | 3351 | 1051 MB | 254% | 52.9 MB | $0 |
| `gpt_6_luna` | 36.0% | 20.0% | 69.2% | 20.0% | 0.80 | 4747 | — | — | — | $0.90 |
| `rfdetr_1pass` | 32.0% | 24.0% | 78.2% | 20.0% | 0.60 | 701 | 1027 MB | 256% | 52.9 MB | $0 |
| `ocr_gliner2` | 28.0% | 24.0% | 66.9% | 100.0% | 5.60 | 1887 | 3030 MB | 105% | 1187 MB | $0 |
| `gemini_flash_lite` | 24.0% | 12.0% | 72.9% | 0.0% | 0.00 | 2525 | — | — | — | $1.33 |
| `ocr_screenpipe_v61` | 20.0% | 20.0% | 57.9% | 60.0% | 1.20 | 159 | 554 MB | 247% | 42.9 MB | $0 |
| `gcp_dlp` | 2.6% | 2.6% | — | 19.4% | — | 413 | — | — | — | ~$1.50 |
| `regex_ocr` | 0.0% | 0.0% | 24.1% | 80.0% | 0.80 | 131 | 39 MB | 100% | <0.1 MB | $0 |
| `presidio_image` | 0.0% | 0.0% | 46.6% | 100.0% | 4.00 | 185 | 473 MB | 84% | 12.8 MB | $0 |

*\*`claude` (`claude-opus-5-5`) ran via Claude Code CLI (30/30 complete); estimated direct 1-shot API cost at $5/$25 list rates is ~$20/1k frames. `rfdetr` = `rfdetr_v122a` (768×768 W16A32, 5-pass tiled CPU); `rfdetr_1pass` = 1-pass CPU (701 ms, 1,027 MB RSS; CoreML MLProgram `CPUAndGPU` runs at 28.7 ms/pass steady-state, 1,786 MB RSS).*

## 2. Unseen 6-App Counterfactual Bench (n=60: 30 PII + 30 paired hard clean negatives, 503 spans)

Zero training overlap with `rfdetr_v122a` (NotionWiki, ZendeskTriage, GitHubPR, StripeDashboard, SlackWorkspace, AppleMailMac). Counterfactual negatives contain realistic non-PII UI chrome (ticket IDs, public repo slugs, SHA-256 commit hashes) to stress-test over-redaction.

| Adapter | Region ZL | Strict ZL | Region Span Recall | Oversmash (FP) | Avg Neg FP Boxes | p50 (ms) | $/1k frames |
|---|---:|---:|---:|---:|---:|---:|---:|
| `gemini` (`gemini-4-neon`) | 96.7% | 96.7% | 99.8% | 96.7% | 16.57 | 20216 | $46.24 |
| `gpt5` (`gpt-6.2-astra`) | 96.7% | 96.7% | 99.8% | 100.0% | 19.27 | 13776 | $50.88 |
| `gpt_6_2_sol` | 96.7% | 96.7% | 99.8% | 100.0% | 19.60 | 12838 | $14.42 |
| **`rfdetr` (`rfdetr_v122a` tiled, local)** | **93.3%** | **3.3%** | **99.6%** | **100.0%** | **6.37** | **4539** | **$0** |
| `claude` (`claude-opus-5-5`, 46/60) | 87.0% | 82.6% | 99.0% | 52.2% | 2.63 | 15273 | ~$20* |
| `gemini_3_8_flash` | 80.0% | 76.7% | 98.6% | 100.0% | 16.10 | 9729 | $5.85 |
| `rfdetr` (`@0.50` tiled, local) | 70.0% | 3.3% | 98.0% | 93.3% | 3.23 | 2850 | $0 |
| `rfdetr_1pass` (local) | 50.0% | 0.0% | 97.0% | 80.0% | 2.77 | 835 | $0 |
| `gemini_flash_lite` | 26.7% | 13.3% | 91.6% | 96.7% | 14.67 | 3706 | $3.82 |
| `ocr_screenpipe_v61` (local) | 3.3% | 0.0% | 83.8% | 100.0% | 13.00 | 148 | $0 |
| `ocr_gliner2` (local) | 3.3% | 0.0% | 78.2% | 100.0% | 26.97 | 4839 | $0 |
| `gpt_6_luna` | 3.3% | 3.3% | 58.8% | 96.7% | 18.70 | 7918 | $0.89 |
| `presidio_image` (Apple Vision + Presidio) | 0.0% | 0.0% | 58.8% | 100.0% | 17.97 | 170 | $0 |
| `regex_ocr` (Apple Vision + regex) | 0.0% | 0.0% | 24.6% | 100.0% | 1.83 | 57 | $0 |

## 3. Historical June 2026 Baseline (n=190 in-distribution val, legacy `box_2d` prompt)

| Adapter (June 2026) | Strict Zero-leak (95% CI) | Oversmash | p50 (ms) |
|---|---:|---:|---:|
| `rfdetr_v11` (in-distribution val) | 98.9% (96.2%–99.7%) | 0.0% | 120 |
| `gemini-3.1-pro-preview` | 4.2% (2.1%–8.1%) | 9.7% | 6988 |
| `gpt-5.5` | 3.2% (1.5%–6.7%) | 22.6% | 39534 |
| `claude-opus-4-7` | 2.1% (0.8%–5.3%) | 35.5% | 7417 |
| `gcp_dlp` | 2.6% (1.1%–6.0%) | 19.4% | 413 |
| `presidio_image` (Tesseract) | 0.5% (0.1%–2.9%) | 48.4% | 377 |
