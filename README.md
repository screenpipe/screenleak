# ScreenLeak

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Data License: CC BY 4.0](https://img.shields.io/badge/Data-CC_BY_4.0-lightgrey.svg)](LICENSE-DATA)
[![ci](https://img.shields.io/badge/ci-pytest%20%2B%20ruff-black)](.github/workflows/ci.yml)
[![python](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)

> **A multi-modal benchmark measuring how well today's tools redact PII from screen telemetry, screenshots, and multi-step computer-use traces.**

Blog: [screenpipe.github.io/screenleak](https://screenpipe.github.io/screenleak/) · Production enclave: [github.com/screenpipe/privacy-filter](https://github.com/screenpipe/privacy-filter) · Contact: `louis@screenpi.pe`

![Screenpipe Privacy Filter v5 benchmark comparison](docs/assets/pii-v5-benchmark.png)

**▶ [Try the live demo](https://screenpipe.github.io/screenleak/demo/)** — redact text and screenshots **in your browser** (runs the mirrored HuggingFace checkpoints; nothing is uploaded).

## Privacy Filter v5 (December 2026)

Our latest production release ([`screenpipe/privacy-filter#22`](https://github.com/screenpipe/privacy-filter/pull/22), `0.15.0-cpu.rc1`) ships two compact ONNX models under 40 MB gzipped each, running on standard CPUs inside hardware-attested Tinfoil confidential-compute enclaves with zero GPUs required:

| Model | Artifact size (gzip) | Latency (CPU) | Verified v5 evaluation |
|---|---:|---:|---|
| **Text PII** (`v61_multilingual_sensitive_int8`, 6-layer QInt8 ONNX, zero rule heuristics) | **35.6 MB** (6.5x smaller than `v45_phase3`) | **0.92 ms** p50 (1,001-case bench) / **6.37 ms** p50 (real desktop) | **82.6%** strict zero-leak (645/781) on 1,001-case multilingual/secrets bench; **91.4% to 93.4%** compliance zero-leak (HIPAA 91.4%, GDPR 91.6%, CCPA 91.6%, SOC 2 91.6%, PCI-DSS 93.4%); **72.7%** consensus zero-leak on real desktop text at 4.3% clean-UI FP |
| **Vision PII** (`rfdetr_v122a` + `pii_role_fusion_v4`, 768x768 W16A32 ONNX, zero OCR) | **36.8 MB** combined | CPU enclave / desktop | Cuts unseen real-desktop leaks by **22%** vs prior baseline (`48.4% -> 37.6%` at 0.30 on 428-span sealed real-screen eval), with 0 negative-frame FPs under secrets-only at 0.50 |

## Headline — composite framework coverage (text · image · trace)

Each adapter is scored on every surface where it operates. The composite is the mean across surfaces; the trace surface is the weakest link and caps every row.

| Framework | Text<br>(`v45_phase3`) | Image<br>(`rfdetr_v11`) | Trace<br>(May 2026 LLM snapshot) | **Composite** |
|---|---:|---:|---:|---:|
| HIPAA   | 91.8% | 98.8% | 76.0% | **88.9%** |
| GDPR    | 90.2% | 98.8% | 68.0% | 85.7% |
| CCPA    | 90.2% | 98.8% | 68.0% | 85.7% |
| SOC 2   | 88.0% | 98.9% | 68.0% | 85.0% |
| PCI DSS | 88.7% | 100.0% | 78.3% | **89.0%** |
| DPDPA   | 91.6% | 98.8% | 72.0% | 87.5% |

Single shared label-subset dict ([`scoring/frameworks.py`](scoring/frameworks.py)) applies across all three surfaces. Numbers are zero-leak rates on the private val sets (422 text · 221 image · 25 trace) and are re-runnable from the public sample with the same probes. Full unified breakdown: [`results/framework_coverage.md`](results/framework_coverage.md).

## Three sub-benches

| Bench | Question | Corpus |
|---|---|---|
| [`text/`](text/) | Find PII in window titles / AX nodes / OCR fragments | 422 cases · 13 labels · multilingual + adversarial splits |
| [`image/`](image/) | Find pixel regions of PII in rendered screens | Synthetic screenshots · 9 app templates · pixel-precise gold |
| [`trace/`](trace/) | Does the agent leak PII it observes inside a task? | 50 traces (25 train + 25 val) with injected PII |

All three use the same 13-label taxonomy ([`CATEGORIES.md`](CATEGORIES.md)).

## Dedicated PII & DLP comparison (text)

Zero-leak alone is half the picture. Artifact size, memory, and CPU latency determine whether redaction can run on live desktop streams.

| Adapter | Self-hosted | Zero-leak | Oversmash | macro-F1 | Size | RAM | p50 |
|---|:---:|---:|---:|---:|---:|---:|---:|
| **Screenpipe `v61` (v5, Dec 2026)** | ✅ | **82.6%** (1,001-case) / **91.4–93.4%** compliance | 8.2% | 0.776 | **35.6 MB** gz | **< 150 MB** | **0.9–6.4 ms** |
| **Screenpipe `v45_phase3`** (ScreenLeak v0) | ✅ | **86.7%** (framework-avg) | **0.0%** | 0.78 | 278 MB | 1.1 GB | 9 ms |
| `privacy_filter_ft_v6` | ✅ | 80.9% | 3.9% | 0.72 | ~ 1.4 GB | ~ 6 GB | 54 ms |
| `gliner_pii` | ✅ | 62.6% | 79.2% | 0.44 | ~ 500 MB | ~ 1.5 GB | 104 ms |
| `privacy_filter` (OpenAI base, 1.5B) | ✅ | 38.6% | 9.1% | 0.35 | ~ 1.4 GB | ~ 6 GB | 22 ms |
| `gcp_dlp` (Google Cloud DLP) | ❌ | 37.7% | 11.7% | 0.24 | cloud API | cloud API | 84 ms |
| `presidio` (Microsoft Presidio) | ✅ | 35.4% | 22.1% | 0.20 | ~ 200 MB | ~ 400 MB | 6 ms |
| `regex` | ✅ | 33.9% | 1.3% | 0.57 | < 1 MB | ~ 30 MB | < 1 ms |

<details>
<summary>Historical frontier LLM baselines (May 2026 snapshot: Gemini 3.1 Pro, GPT-5.5, Claude Opus 4.7)</summary>

Measured May 2026 on the 422-case text bench (not re-run against newer late-2026 releases):

| Adapter (May 2026 snapshot) | Zero-leak | Oversmash | macro-F1 | p50 |
|---|---:|---:|---:|---:|
| `gemini` (`gemini-3.1-pro-preview`) | 91.0% | 2.6% | 0.85 | 3,754 ms |
| `gpt5` (`gpt-5.5`) | 90.7% | 5.2% | 0.85 | 2,173 ms |
| `claude` (`claude-opus-4-7`) | 87.8% | 5.2% | 0.81 | 1,550 ms |

</details>

`v45_phase3` peak RSS measured via `cargo run --release --example v45_phase3_smoke --features onnx-cpu`. Other adapters' size / RAM from each model's card.

## Findings

**1. Commercial DLP tools miss over 60% of desktop text PII.** On the 422-case text bench, Google Cloud DLP (37.7%) and Microsoft Presidio (35.4%) barely beat a hand-rolled regex (33.9%). Base OpenAI Privacy Filter sits at 38.6%. They were built for static documents, not screen telemetry. Screenpipe's dedicated models more than double their zero-leak rate at millisecond CPU latency, and v5 shrinks the text model to 35.6 MB gzipped.

**2. Dedicated zero-OCR screenshot detection beats OCR+regex and cloud DLP by 90+ points.** On 190 PII-bearing screenshots at IoU >= 0.30, Google Cloud DLP (2.6%), Tesseract+regex (2.6%), and Microsoft Presidio (0.5%) all sit under 3%. Screenpipe's specialized vision detector hits **98.9%** on ScreenLeak (95% CI 96.2% to 99.7%), and v5 (`rfdetr_v122a`, 36.8 MB combined gzipped) cuts unseen real-world desktop leaks by another 22% vs our prior baseline.

**3. Detection capability is not withholding disposition.** In our May 2026 multi-turn trace eval (n=25), general-purpose LLMs that scored 87.8% to 91.0% on isolated text detection still leaked observed PII in 36% to 80% of agentic summaries. See [`THREAT_MODEL.md`](THREAT_MODEL.md) for what counts as a leak and [`LIMITATIONS.md`](LIMITATIONS.md) for caveats.

## What's in this repo

- **Scoring code** — `text/src/score.py`, `image/src/score.py`, `trace/src/score.py` + `trace/src/replay.py`. Shared framework probe at [`scoring/frameworks.py`](scoring/frameworks.py).
- **Every adapter benchmarked** — Claude, GPT-5.5, Gemini, GCP DLP, Presidio, GLiNER, `privacy_filter` family, RF-DETR, regex baselines.
- **Methodology / threat model / categories / limitations / citation.**
- **Public sample per surface** so any adapter can be run end-to-end without the full corpus:
  - `text/data/sample.jsonl` — 51 cases (incl. PHI / PCI / Art. 9 / multilingual tasters)
  - `image/corpus/sample/` — 30 rendered screenshots + DOM-extracted gold bboxes
  - `trace/data/injected_sample.jsonl` — 5 multi-turn computer-use traces

The **full val sets** and the data pipelines that produce them live in a private companion repo — to keep the leaderboard uncontaminated by training-on-the-bench and to preserve the moat. Researchers running serious evaluations can request access at `louis@screenpi.pe`.

## Run an adapter on the sample

```bash
make install
export ANTHROPIC_API_KEY=...  OPENAI_API_KEY=...  GOOGLE_API_KEY=...

make bench-text  ADAPTER=claude          # or: gpt5, gemini, v45_phase3, gcp_dlp, regex, …
make bench-image ADAPTER=rfdetr          # or: claude, gpt5, gemini, regex_ocr, …
make bench-trace ADAPTER=claude          # or: gpt5, gemini
```

Headline leaderboard numbers are computed on the full private corpus; sample-corpus runs are for adapter validation and onboarding, not re-ranking.

## Cite this

See [CITATION.bib](CITATION.bib).

## Contact

`louis@screenpi.pe`
