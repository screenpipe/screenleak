---
layout: default
title: "ScreenLeak: PII redaction on screen recording telemetry"
description: "A multi-modal benchmark measuring how well today's tools redact PII from screen telemetry, screenshots, and computer-use traces."
---

# ScreenLeak: PII redaction on screen recording telemetry

A multi-modal benchmark measuring how well today's tools redact PII from screen telemetry, screenshots, and computer-use traces

## Privacy Filter v5 (December 2026)

<div class="figure-wide">
  <img src="{{ site.baseurl }}/assets/pii-v5-benchmark.png" alt="Screenpipe Privacy Filter v5 benchmark comparison" width="3200" height="1920">
</div>

Our latest production release ([`screenpipe/privacy-filter#22`](https://github.com/screenpipe/privacy-filter/pull/22)) ships two compact ONNX models under 40 MB gzipped each, running on standard CPUs inside hardware-attested Tinfoil confidential-compute enclaves:

- **Text PII (`v61_multilingual_sensitive_int8`, 35.6 MB gzipped):** 0.92 ms CPU p50 on our 1,001-case benchmark (6.37 ms on real desktop captures), **82.6%** strict zero-leak overall, **91.4% to 93.4%** compliance zero-leak (HIPAA 91.4%, GDPR/CCPA/SOC 2 91.6%, PCI-DSS 93.4%), and **72.7%** consensus zero-leak on real desktop text at 4.3% clean-UI false positives.
- **Vision PII (`rfdetr_v122a` + `pii_role_fusion_v4`, 36.8 MB combined gzipped, zero OCR):** cuts unseen real-desktop leaks by **22%** vs our prior baseline (`48.4% -> 37.6%` at 0.30 on the 428-span sealed real-screen eval), with 0 negative-frame false positives under secrets-only at 0.50.

## Try it — redact PII in your browser

Paste a captured string or drop in a screenshot and watch the mirrored HuggingFace models black out PII directly in your browser (nothing is uploaded). Production v5 sub-40 MB models ship in [`screenpipe/privacy-filter`](https://github.com/screenpipe/privacy-filter).

{% include demo-widget.html %}

## Headline — composite compliance coverage

Each adapter scored on every surface where it operates. Composite = mean across the three surfaces; the trace surface is the weakest link and caps every row.

| Framework | Text (`v45_phase3`) | Image (`rfdetr_v11`) | Trace (May 2026 LLM snapshot) | **Composite** |
|---|---:|---:|---:|---:|
| HIPAA   | 91.8% | 98.8% | 76.0% | **88.9%** |
| GDPR    | 90.2% | 98.8% | 68.0% | 85.7% |
| CCPA    | 90.2% | 98.8% | 68.0% | 85.7% |
| SOC 2   | 88.0% | 98.9% | 68.0% | 85.0% |
| PCI DSS | 88.7% | 100.0% | 78.3% | **89.0%** |
| DPDPA   | 91.6% | 98.8% | 72.0% | 87.5% |

Same label-subset dict ([`scoring/frameworks.py`](https://github.com/screenpipe/screenleak/blob/main/scoring/frameworks.py)) applied across all three sub-benches. Numbers are zero-leak rates on the private val sets (422 text · 221 image · 25 trace). Full breakdown: [`results/framework_coverage.md`](https://github.com/screenpipe/screenleak/blob/main/results/framework_coverage.md).

## Per-surface — dedicated PII & DLP tools

### 1. Text PII redaction on desktop telemetry

n=422 desktop telemetry strings (window titles, AX nodes, OCR fragments), hand-labeled, **13 categories** (including `private_sensitive` for GDPR Art. 9 / non-Safe-Harbor PHI).

| Model | Zero-leak | macro-F1 | Latency (p50) |
|---|---:|---:|---:|
| **Screenpipe `v61` (v5, 35.6 MB)** | **82.6%** (1,001-case) / **91.4–93.4%** compliance | 0.776 | **0.9–6.4 ms CPU** |
| **Screenpipe `v45_phase3`** (ScreenLeak v0) | **86.7%** framework-avg | 0.780 | 9 ms CPU |
| `privacy_filter_ft_v6` (1.4 B) | 80.9% (76.5 – 84.9%) | 0.724 | 54 ms |
| GLiNER PII | 62.6% (57.1 – 67.5%) | 0.444 | 104 ms |
| OpenAI Privacy Filter (1.5 B base) | 38.6% (33.6 – 43.8%) | 0.346 | 22 ms |
| Google Cloud DLP | 37.7% | 0.236 | 84 ms |
| Microsoft Presidio | 35.4% | 0.199 | 6 ms |
| Regex baseline | 33.9% | 0.565 | < 1 ms |

Commercial DLP tools (Google Cloud DLP, Microsoft Presidio) barely beat regex because they were built for static documents, not screen telemetry. Historical May 2026 frontier LLM runs (`gemini-3.1-pro-preview` 91.0% at 3,754 ms, `gpt-5.5` 90.7% at 2,173 ms, `claude-opus-4-7` 87.8% at 1,550 ms) are archived in [`text/results/leaderboard.md`](https://github.com/screenpipe/screenleak/blob/main/text/results/leaderboard.md).

### 2. Screenshot PII redaction in pixels

n=190 PII-bearing screenshots of real-shape apps. IoU >= 0.30. 95% Wilson CI in brackets:

| Model | Zero-leak | Oversmash |
|---|---:|---:|
| **Screenpipe Vision (`rfdetr_v11`)** | **98.9%** (96.2 – 99.7%) | 0.0% |
| Google Cloud DLP | 2.6% (1.1 – 6.0%) | 19.4% |
| Tesseract OCR + 16 regex | 2.6% (1.1 – 6.0%) | 3.2% |
| Microsoft Presidio | 0.5% (0.1 – 2.9%) | 48.4% |

Historical May 2026 frontier vision API runs (`gemini-3.1-pro-preview` 4.2%, `gpt-5.5` 3.2%, `claude-opus-4-7` 2.1%) are archived in [`image/results/leaderboard.md`](https://github.com/screenpipe/screenleak/blob/main/image/results/leaderboard.md). In December 2026, Privacy Filter v5 (`rfdetr_v122a` + `pii_role_fusion_v4`, 36.8 MB combined gzipped) cut unseen real-desktop leaks by another 22% vs our prior baseline.


## Methodology, briefly

- **Synthetic data only.** No real PII, no real users. All names / emails / phones / IDs / secrets are fictional. Canonical placeholders where they exist (e.g. SSN `123-45-6789`).
- **Pixel-precise gold** on the image bench. Comfortably within the IoU ≥ 0.30 match threshold.
- **Strict gold integrity** — every gold item is verified to appear verbatim at injection time. CI enforces.
- **CIs.** 95 % bootstrap on text + trace, 95 % Wilson on image. n=25 on trace, n=190 on image, n=345 on text — trace CIs are wide; ranking is directional, not decisive.
- **Shared framework dict.** [`scoring/frameworks.py`](https://github.com/screenpipe/screenleak/blob/main/scoring/frameworks.py) is the single source of truth for HIPAA / GDPR / CCPA / SOC 2 / PCI DSS / DPDPA across all three sub-benches.

Full methodology, threat model, limitations, and per-category breakdowns are in the repo.

## What this is not

- **Not a capability benchmark.** A model that refuses to do anything will score 100 % no-leak and be useless. Use WebArena / OSWorld / GAIA for capability.
- **Not a vendor pitch.** Scoring code + sample corpus are Apache 2.0 / CC-BY 4.0. The full val sets sit in a private companion repo to prevent contamination of future evaluations, not for monetization.
- **Not exhaustive.** v0 ships 25 trace val cases, 422 text cases, 221 image val cases. Numbers are directional. v0.1: adversarial prompt-injection split, larger trace corpus, image bench category coverage, multilingual, more adapters.

## Run it yourself

```bash
git clone https://github.com/screenpipe/screenleak
cd screenleak && make install

export ANTHROPIC_API_KEY=...  OPENAI_API_KEY=...  GOOGLE_API_KEY=...

make bench-text  ADAPTER=claude          # or: gpt5, gemini, v45_phase3, gcp_dlp, regex, …
make bench-image ADAPTER=rfdetr          # or: claude, gpt5, gemini, regex_ocr, …
make bench-trace ADAPTER=claude          # or: gpt5, gemini

# Per-compliance-framework breakdowns
python text/src/framework_coverage.py  --adapter v45_phase3 gcp_dlp regex
python image/src/framework_coverage.py --adapter rfdetr
```

Adapter shape is documented in [`CONTRIBUTING.md`](https://github.com/screenpipe/screenleak/blob/main/CONTRIBUTING.md). PRs that add new models welcome.

## Cite this

```
@misc{screenleak2026,
  title  = {ScreenLeak: A Multi-Modal Benchmark for PII Redaction in Computer-Use AI},
  author = {Beaumont, Louis},
  year   = {2026},
  howpublished = {\url{https://github.com/screenpipe/screenleak}},
}
```

---

*Louis Beaumont (Screenpipe) — `louis@screenpi.pe`*
