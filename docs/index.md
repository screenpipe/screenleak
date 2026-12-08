---
layout: default
title: "ScreenLeak: PII redaction on screen recording telemetry"
description: "A multi-modal benchmark measuring how well today's tools redact PII from screen telemetry, screenshots, and computer-use traces."
---

# ScreenLeak: PII redaction on screen recording telemetry

A multi-modal benchmark measuring how well today's tools redact PII from screen telemetry, screenshots, and computer-use traces — **updated December 2026** with Privacy Filter v5 (`v61_multilingual_sensitive_int8` + `rfdetr_v122a`), GPT-6.2 Astra / Sol / Luna, Gemini 4 Neon / 3.8 Flash, Claude Opus 5.5, Gemma 4, Fastino GLiNER2-PII, Nym mmBERT, and Piiranha v1.

## Privacy Filter v5.3 — Pure-Rust Enclave (`v0.19.0-cpu.rc1`, December 2026)

<div class="figure-wide">
  <img src="{{ site.baseurl }}/assets/pii-v5-benchmark.png" alt="Screenpipe Privacy Filter v5 benchmark comparison" width="3200" height="1920">
</div>

Our latest production release ([`screenpipe/privacy-filter` `v0.19.0-cpu.rc1`](https://github.com/screenpipe/privacy-filter/releases/tag/v0.19.0-cpu.rc1)) runs as a **100% pure-Rust** single-binary Axum + ONNX Runtime service (zero Python, zero OCR, zero GPUs) inside hardware-attested AMD SEV-SNP Tinfoil confidential-compute enclaves:

- **Text PII (`v61` + `v69c` dual-backbone QInt8 ONNX):** **16.6 ms** CPU p50 (**0.76 ms** on `v61` 35.6 MB desktop), **90.4%** strict / **94.2%** binary zero-leak on ScreenLeak 422 with **1.3% oversmash FP** (lowest of any neural model, **0.918 Macro-F1**, beating Gemini Flash Lite 89.6%, Gemma 4 26B 88.8%, and Claude 87.8% at $0), and **87.5%** (683/781) on the 1,001-case bench at **5.9% FP**.
- **Vision PII (`rfdetr_v130a` + `pii_role_fusion_v4` + native `1:1` `pii_crop_verifier_v8`, 39.2 MB combined gz, zero OCR):** **85.7%** visible-only frontier secret recall with **0/20 clean FP** (strictly beating Gemini 4 Neon's 1/20 FP), **1/64** cross-OS clean FP (`0.011%` masked area), **0** harmless tokens destroyed under secrets-only on 428-span sealed real-screen eval, and **1.77 s** 5-tile parallel CPU enclave latency (**183 ms** CoreML).

## Try it — redact PII in your browser

Paste a captured string or drop in a screenshot and watch the mirrored HuggingFace models black out PII directly in your browser (nothing is uploaded). Production v5 sub-40 MB models ship in [`screenpipe/privacy-filter`](https://github.com/screenpipe/privacy-filter).

{% include demo-widget.html %}

## 1. Text PII Redaction (ScreenLeak n=422)

<div class="figure-wide">
  <img src="{{ site.baseurl }}/assets/text-pii-benchmark-2026-12.png" alt="ScreenLeak Text PII Benchmark — December 2026">
</div>

n=422 desktop telemetry strings (345 PII-bearing, 77 clean negatives, 13 categories). Every local model was profiled in an isolated subprocess on Apple Silicon arm64:

| Model | Local | Strict ZL | Binary ZL | Oversmash (FP) | Macro-F1 | Disk | Peak RSS | p50 | $/1k calls |
|---|:---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **GPT-6 Luna** | ❌ | **94.8%** | 95.9% | 2.6% | 0.951 | — | — | 1,170 ms | $0.08 |
| Gemini 3.8 Flash | ❌ | 94.5% | **98.0%** | 2.6% | 0.944 | — | — | 2,646 ms | $0.54 |
| Gemini 4 Neon | ❌ | 92.8% | 97.4% | 2.6% | 0.940 | — | — | 3,102 ms | $4.65 |
| GPT-6.2 Astra | ❌ | 92.8% | 97.1% | 3.9% | 0.915 | — | — | 2,841 ms | $4.95 |
| GPT-6.2 Sol | ❌ | 92.8% | 96.5% | 3.9% | 0.904 | — | — | 1,545 ms | $1.48 |
| Gemma 4 31B *(open-weights)* | ❌ | 91.2% | 96.5% | 3.9% | 0.921 | — | — | 10,218 ms | $0 (free) |
| **`screenpipe v0.19 (v61+v69c)`** ⭐ | ✅ | **90.4%** | **94.2%** | **1.3%** | **0.918** | **189.6 MB** | **833 MB** | **16.6 ms** | **$0** |
| **`screenpipe_v61`** ⭐ | ✅ | **85.2%** | **90.1%** | **3.9%** | **0.872** | **42.9 MB** | **549 MB** | **0.76 ms** | **$0** |
| Fastino GLiNER2-PII | ✅ | 67.0% | 79.1% | 68.8% | 0.543 | 1,187 MB | 3,031 MB | 148.7 ms | $0 |
| Nym mmBERT-base | ✅ | 62.9% | 79.7% | 41.6% | 0.402 | 1,188 MB | 1,226 MB | 50.3 ms | $0 |
| GLiNER multi-PII | ✅ | 61.7% | 74.5% | 79.2% | 0.476 | 1,106 MB | 2,808 MB | 85.0 ms | $0 |
| Google Cloud DLP *(Jun '26)* | ❌ | 37.7% | — | 11.7% | 0.236 | — | — | 84 ms | ~$1–$3 |
| Regex baseline | ✅ | 33.9% | 36.5% | 1.3% | 0.598 | <0.1 MB | 26 MB | 0.01 ms | $0 |
| Microsoft Presidio | ✅ | 30.7% | 52.2% | 48.0% | 0.245 | 12.8 MB | 473 MB | 5.6 ms | $0 |
| Piiranha v1 | ✅ | 17.1% | 34.8% | 18.2% | 0.251 | 1,081 MB | 1,119 MB | 63.4 ms | $0 |

**`screenpipe_v61`** (42.9 MB raw / 35.6 MB gzip QInt8 ONNX, **0.76 ms p50**, **549 MB Peak RSS**, **$0**) beats the strongest open-source PII model (`gliner2_pii`) by **+18.2 pts strict zero-leak**, **17× lower oversmash**, **195× lower latency**, and **5.5× less RAM**, while beating GPT-6.2 Astra and Gemini 4 Neon on `secret` (93% vs 79%), `private_url` (100% vs 85%), and `private_company` (86% vs 84%).

## 2. Image PII Redaction — December 2026 Frontier Vision Leap vs Local RF-DETR

<div class="figure-wide">
  <img src="{{ site.baseurl }}/assets/image-pii-benchmark-2026-12.png" alt="ScreenLeak Image PII Benchmark — December 2026">
</div>

Between June 2026 and December 2026, frontier vision models leaped from **2–4%** to **52–56%** on ScreenLeak Sample 30 and **96.7%** on unseen 6-app SaaS layouts once prompted with explicit `{x0, y0, x1, y1}` coordinates. The tradeoff is now **latency (6–20 s vs 183 ms), cost ($14–$61/1k vs $0), privacy, and over-redaction on clean enterprise UIs**:

| Model | Local | Unseen 6-App Region ZL | Unseen 6-App Span Rec | Avg Neg FP Boxes | Sample-30 Region ZL | p50 | $/1k frames |
|---|:---:|---:|---:|---:|---:|---:|---:|
| Gemini 4 Neon | ❌ | **96.7%** | **99.8%** | 16.57 | **56.0%** | 10.7–20.2 s | $22.7–$46.2 |
| GPT-6.2 Astra | ❌ | **96.7%** | **99.8%** | 19.27 | 52.0% | 6.4–13.8 s | $50.9–$61.4 |
| GPT-6.2 Sol | ❌ | **96.7%** | **99.8%** | 19.60 | 48.0% | 5.4–12.8 s | $14.4–$18.7 |
| **`rfdetr_v122a` (53 MB, tiled)** ⭐ | ✅ | **93.3%** | **99.6%** | **6.37** | 36.0% | **183 ms CoreML** | **$0** |
| Claude Opus 5.5 | ❌ | 87.0% *(46/60)* | 99.0% | 2.63 | 52.0% | 8.0–15.3 s | ~$20 |
| Gemini 3.8 Flash | ❌ | 80.0% | 98.6% | 16.10 | 40.0% | 5.7–9.7 s | $2.7–$5.9 |
| Apple Vision OCR + `v61` | ✅ | 3.3% | 83.8% | 13.00 | 20.0% | 159 ms | $0 |
| Apple Vision OCR + GLiNER2 | ✅ | 3.3% | 78.2% | 26.97 | 28.0% | 1.9–4.8 s | $0 |
| Apple Vision OCR + Presidio | ✅ | 0.0% | 58.8% | 17.97 | 0.0% | 185 ms | $0 |

## Methodology, briefly

- **Synthetic data only.** No real PII, no real users. Sealed real-desktop evaluations remain strictly local and are never sent to external APIs.
- **Fair VLM coordinate prompting.** Explicit `{x0, y0, x1, y1}` named fields in 0–1000 normalized space remove the `[y0, x0, y1, x1]` vs `[x0, y0, x1, y1]` transposition bug from v0.1, and `maxOutputTokens=8192` prevents dense-screen truncation.
- **Isolated hardware profiling.** Every local adapter runs in its own fresh process to report uncontaminated `ru_maxrss` Peak RSS, CPU %, cold load time, and p50/p95 latency.

Full leaderboards, methodology, threat model, and adapters: [github.com/screenpipe/screenleak](https://github.com/screenpipe/screenleak).

---

*Louis Beaumont (Screenpipe) — `louis@screenpi.pe`*
