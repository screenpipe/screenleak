# ScreenLeak — Unified Leaderboard

Higher is better across all three columns. "—" = adapter not run on that sub-bench. See per-sub-bench tables for CIs and per-category breakdowns.

| Model | Text zero-leak | Image zero-leak | Trace no-leak | Local? |
|---|---:|---:|---:|:---:|
| `gpt5` | 92.8% | 52.0% | 64.0% | ❌ |
| `claude` | 87.8% | 52.0% | 36.0% | ❌ |
| `gemini` | 92.8% | 56.0% | 20.0% | ❌ |
| `gpt_6_2_sol` | 92.8% | 48.0% | — | ❌ |
| `gemma_4_31b` | 91.2% | 44.0% | — | ❌ |
| `gemini_3_8_flash` | 94.5% | 40.0% | — | ❌ |
| `gpt_6_luna` | 94.8% | 36.0% | — | ❌ |
| `rfdetr` | — | 36.0% | — | ✅ |
| `rfdetr_1pass` | — | 32.0% | — | ✅ |
| `ocr_gliner2` | — | 28.0% | — | ✅ |
| `gemini_flash_lite` | 89.6% | 24.0% | — | ❌ |
| `ocr_screenpipe_v61` | — | 20.0% | — | ✅ |
| `gcp_dlp` | 37.7% | 2.6% | — | ❌ |
| `regex_ocr` | — | 0.0% | — | ✅ |
| `presidio_image` | — | 0.0% | — | ✅ |
| **`screenpipe_v0_19_enclave`** | **90.4%** | — | — | ✅ |
| `gemma_4_26b_a4b` | 88.8% | — | — | ❌ |
| `screenpipe_v61` | 85.2% | — | — | ✅ |
| `screenpipe_v53` | 84.6% | — | — | ✅ |
| `privacy_filter_ft_v6` | 80.9% | — | — | ❌ |
| `privacy_filter_ft_v3` | 79.4% | — | — | ✅ |
| `opf_rs` | 75.9% | — | — | ✅ |
| `gliner2_pii` | 67.0% | — | — | ✅ |
| `layered` | 65.8% | — | — | ❌ |
| `nym_mmbert_base` | 62.9% | — | — | ✅ |
| `gliner_pii` | 61.7% | — | — | ✅ |
| `nym_mmbert_small` | 59.4% | — | — | ✅ |
| `privacy_filter` | 38.6% | — | — | ✅ |
| `regex` | 33.9% | — | — | ✅ |
| `presidio` | 30.7% | — | — | ✅ |
| `piiranha_v1` | 17.1% | — | — | ✅ |
| `distilbert_pii_en` | 15.4% | — | — | ✅ |

## Adapter → model

| Adapter | Model id |
|---|---|
| `gpt5` | `gpt-6.2-astra (Dec '26 text/image) / gpt-5.5 (Jun '26 trace)` |
| `claude` | `claude-opus-5-5 (image Dec '26) / claude-opus-4-7 (text/trace Jun '26)` |
| `gemini` | `gemini-4-neon (Dec '26 text/image) / gemini-3.1-pro (Jun '26 trace)` |
| `gpt_6_2_sol` | `gpt-6.2-sol` |
| `gemma_4_31b` | `google/gemma-4-31b-it (open-weights)` |
| `gemini_3_8_flash` | `gemini-3.8-flash` |
| `gpt_6_luna` | `gpt-6-luna` |
| `rfdetr` | `screenpipe/rfdetr_v122a (RF-DETR-Nano 768x768 W16A32, 52.9 MB, 5-pass tiled)` |
| `rfdetr_1pass` | `screenpipe/rfdetr_v122a (RF-DETR-Nano 768x768 W16A32, 52.9 MB, 1-pass)` |
| `ocr_gliner2` | `Apple Vision OCR + fastino/gliner2-privacy-filter-PII-multi` |
| `gemini_flash_lite` | `gemini-flash-lite-latest` |
| `ocr_screenpipe_v61` | `Apple Vision OCR + screenpipe_v61 QInt8 ONNX` |
| `gcp_dlp` | `Google Cloud DLP / Sensitive Data Protection (cloud API)` |
| `regex_ocr` | `Apple Vision OCR + 16 regex (deterministic baseline)` |
| `presidio_image` | `Apple Vision OCR + microsoft/presidio-analyzer` |
| `gemma_4_26b_a4b` | `google/gemma-4-26b-a4b-it (open-weights MoE)` |
| `screenpipe_v0_19_enclave` | `screenpipe/privacy-filter v0.19.0 pure-Rust dual-backbone v61 (6L-384) + v69c (12L-768) QInt8 ONNX (90.4% sZL, 1.3% FP, 16.6 ms)` |
| `screenpipe_v61` | `screenpipe/pii-redactor v61_multilingual_sensitive_int8 (42.9 MB QInt8 ONNX, 0.76 ms)` |
| `screenpipe_v53` | `screenpipe/pii-redactor v53_multilingual_sensitive_int8 (42.9 MB QInt8 ONNX)` |
| `privacy_filter_ft_v6` | `screenpipe/pii-redactor v6 (fine-tune)` |
| `privacy_filter_ft_v3` | `screenpipe/pii-redactor v3 (fine-tune)` |
| `opf_rs` | `screenpipe/pii-redactor (1.4B MoE NER, fine-tune)` |
| `gliner2_pii` | `fastino/gliner2-privacy-filter-PII-multi (Apache-2.0)` |
| `layered` | `(stacked baseline)` |
| `nym_mmbert_base` | `jhu-clsp/mmBERT-base PII (ModernBERT multilingual)` |
| `gliner_pii` | `urchade/gliner_multi_pii-v1` |
| `nym_mmbert_small` | `jhu-clsp/mmBERT-small PII ONNX (ModernBERT multilingual)` |
| `privacy_filter` | `openai/privacy-filter (1.5B / 50M-active, base)` |
| `regex` | `(deterministic baseline, no model)` |
| `presidio` | `microsoft/presidio-analyzer (spaCy en_core_web_sm)` |
| `piiranha_v1` | `iiiorg/piiranha-v1-detect-personal-information (mDeBERTa-v3-base)` |
| `distilbert_pii_en` | `distilbert-base-cased-pii-en` |

_Per-sub-bench leaderboards: [text](../text/results/leaderboard.md), [image](../image/results/leaderboard.md), [trace](../trace/results/leaderboard.md)._

_See [METHODOLOGY.md](../METHODOLOGY.md) for scoring rules and [LIMITATIONS.md](../LIMITATIONS.md) for caveats._