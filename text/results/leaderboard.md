# Leaderboard

Updated **2026-12-04**. Sorted by **strict zero-leak rate** (the % of PII-bearing cases where ALL gold spans were caught with matching canonical label at char IoU >= 0.50). **Binary ZL** measures whether every gold PII span was caught regardless of taxonomy label mismatch. Bench size: **422 cases** (345 PII-bearing, 77 clean negatives).

| Adapter | Zero-leak (strict) | Binary ZL | Oversmash (FP) | Macro-F1 | Micro-F1 | p50 (ms) | p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `gpt_6_luna` | 94.8% | 95.9% | 2.6% | 0.951 | 0.954 | 1170 | 1963 |
| `gemini_3_8_flash` | 94.5% | 98.0% | 2.6% | 0.944 | 0.953 | 2646 | 7774 |
| `gemini` | 92.8% | 97.4% | 2.6% | 0.940 | 0.942 | 3102 | 4908 |
| `gpt5` | 92.8% | 97.1% | 3.9% | 0.915 | 0.940 | 2841 | 3706 |
| `gpt_6_2_sol` | 92.8% | 96.5% | 3.9% | 0.904 | 0.935 | 1545 | 2067 |
| `gemma_4_31b` | 91.2% | 96.5% | 3.9% | 0.921 | 0.929 | 10218 | 29616 |
| `gemini_flash_lite` | 89.6% | 94.2% | 22.1% | 0.886 | 0.887 | 808 | 979 |
| `gemma_4_26b_a4b` | 88.8% | 90.9% | 1.3% | 0.902 | 0.913 | 10883 | 42444 |
| `claude` | 87.8% | — | 5.2% | 0.809 | 0.867 | 1550 | 2879 |
| `screenpipe_v61` | 85.2% | 90.1% | 3.9% | 0.872 | 0.892 | 0.76 | 1.35 |
| `screenpipe_v53` | 84.6% | 89.9% | 3.9% | 0.867 | 0.887 | 1.98 | 4.13 |
| `privacy_filter_ft_v6` | 80.9% | — | 3.9% | 0.724 | 0.854 | 54 | 99 |
| `privacy_filter_ft_v3` | 79.4% | — | 7.8% | 0.689 | 0.823 | 118 | 237 |
| `opf_rs` | 75.9% | — | 7.8% | 0.677 | 0.785 | 0 | 0 |
| `gliner2_pii` | 67.0% | 79.1% | 68.8% | 0.543 | 0.580 | 149 | 1302 |
| `layered` | 65.8% | — | 2.6% | 0.712 | 0.765 | 23 | 24 |
| `nym_mmbert_base` | 62.9% | 79.7% | 41.6% | 0.402 | 0.548 | 50 | 105 |
| `gliner_pii` | 61.7% | 74.5% | 79.2% | 0.476 | 0.526 | 85 | 240 |
| `nym_mmbert_small` | 59.4% | 81.7% | 35.1% | 0.361 | 0.483 | 15 | 26 |
| `privacy_filter` | 38.6% | — | 9.1% | 0.346 | 0.526 | 22 | 23 |
| `gcp_dlp` | 37.7% | — | 11.7% | 0.236 | 0.368 | 84 | 185 |
| `regex` | 33.9% | 36.5% | 1.3% | 0.598 | 0.526 | 0.01 | 0.02 |
| `presidio` | 30.7% | 52.2% | 48.0% | 0.245 | 0.341 | 5.6 | 20.1 |
| `piiranha_v1` | 17.1% | 34.8% | 18.2% | 0.251 | 0.312 | 63 | 164 |
| `distilbert_pii_en` | 15.4% | 24.6% | 15.6% | 0.123 | 0.184 | 13.4 | 27.0 |

*Notes: `gemini` = `gemini-4-neon` (thinking_level=low); `gpt5` = `gpt-6.2-astra` (reasoning.effort=low); `gemma_4_31b` (419/422 non-rate-limited) and `gemma_4_26b_a4b` (404/422 non-rate-limited) ran on Google AI Studio free tier; `claude` retains its full-422 `claude-opus-4-7` baseline (live Dec 2026 `claude-opus-5-5` vision results are in `image/results/leaderboard.md`).*

## Per-category strict recall (Dec 2026 evaluated adapters)

| Adapter | person | email | phone | address | url | date | company | repo | handle | channel | id | secret |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `gpt_6_luna` | 96% | 100% | 100% | 100% | 90% | 100% | 90% | 100% | 95% | 100% | 94% | 86% |
| `gemini_3_8_flash` | 95% | 100% | 100% | 100% | 85% | 100% | 90% | 100% | 100% | 100% | 97% | 86% |
| `gemini` (`gemini-4-neon`) | 95% | 100% | 100% | 100% | 85% | 100% | 84% | 95% | 100% | 100% | 97% | 79% |
| `gpt5` (`gpt-6.2-astra`) | 95% | 100% | 100% | 100% | 85% | 100% | 84% | 89% | 100% | 100% | 100% | 79% |
| `gpt_6_2_sol` | 95% | 100% | 100% | 100% | 80% | 100% | 86% | 95% | 100% | 100% | 97% | 79% |
| **`screenpipe_v61`** | **88%** | **98%** | **85%** | **100%** | **100%** | **100%** | **86%** | **79%** | **95%** | **55%** | **74%** | **93%** |
| `gliner2_pii` | 90% | 98% | 92% | 50% | 40% | 100% | 83% | 0% | 77% | 0% | 29% | 50% |
| `nym_mmbert_base` | 86% | 100% | 92% | 50% | 75% | 100% | 63% | 0% | 41% | 0% | 37% | 36% |
| `gliner_pii` | 86% | 88% | 62% | 92% | 70% | 25% | 63% | 37% | 82% | 5% | 20% | 14% |
| `nym_mmbert_small` | 84% | 100% | 92% | 58% | 80% | 100% | 62% | 0% | 0% | 0% | 34% | 14% |
| `regex` | 0% | 96% | 92% | 83% | 90% | 0% | 0% | 89% | 95% | 85% | 23% | 29% |
| `presidio` | 33% | 96% | 100% | 0% | 100% | 100% | 0% | 0% | 0% | 0% | 29% | 0% |
| `piiranha_v1` | 29% | 18% | 62% | 17% | 0% | 100% | 0% | 0% | 77% | 0% | 9% | 7% |
| `distilbert_pii_en` | 21% | 71% | 31% | 17% | 0% | 0% | 0% | 0% | 5% | 0% | 6% | 14% |

## Deployment cost — isolated subprocess measurements (Apple Silicon arm64)

Every local adapter was profiled in its own clean process (`ru_maxrss` Peak RSS, `(user+sys)/wall` CPU %, on-disk artifact size, p50/p95 latency). Cloud costs are computed from actual measured token usage at Dec 2026 list rates.

| Adapter | Local? | Disk Size | Peak RSS | Avg CPU | p50 | p95 | $/1k calls |
|---|:---:|---:|---:|---:|---:|---:|---:|
| `regex` | ✅ | < 0.1 MB | 26 MB | 98% | 0.01 ms | 0.02 ms | $0 |
| **`screenpipe_v61`** | ✅ | **42.9 MB** (35.6 MB gz) | **549 MB** | 393% | **0.76 ms** | **1.35 ms** | **$0** |
| `screenpipe_v53` | ✅ | 42.9 MB | 557 MB | 331% | 1.98 ms | 4.13 ms | $0 |
| `presidio` (spaCy sm) | ✅ | 12.8 MB | 473 MB | 58% | 5.6 ms | 20.1 ms | $0 |
| `distilbert_pii_en` | ✅ | 250 MB | 581 MB | 95% | 13.4 ms | 27.0 ms | $0 |
| `nym_mmbert_small` | ✅ | 409 MB | 1,502 MB | 286% | 15.0 ms | 25.6 ms | $0 |
| `nym_mmbert_base` | ✅ | 1,188 MB | 1,226 MB | 60% | 50.3 ms | 104.5 ms | $0 |
| `piiranha_v1` | ✅ | 1,081 MB | 1,119 MB | 88% | 63.4 ms | 164.1 ms | $0 |
| `gliner_pii` (urchade) | ✅ | 1,106 MB | 2,808 MB | 86% | 85.0 ms | 239.8 ms | $0 |
| `gliner2_pii` (Fastino) | ✅ | 1,187 MB | 3,031 MB | 47% | 148.7 ms | 1,302 ms | $0 |
| `gemini_flash_lite` | ❌ | — | — | — | 808 ms | 979 ms | $0.19 |
| `gpt_6_luna` | ❌ | — | — | — | 1,170 ms | 1,963 ms | $0.08 |
| `gpt_6_2_sol` | ❌ | — | — | — | 1,545 ms | 2,067 ms | $1.48 |
| `gemini_3_8_flash` | ❌ | — | — | — | 2,646 ms | 7,774 ms | $0.54 |
| `gpt5` (`gpt-6.2-astra`) | ❌ | — | — | — | 2,841 ms | 3,706 ms | $4.95 |
| `gemini` (`gemini-4-neon`) | ❌ | — | — | — | 3,102 ms | 4,908 ms | $4.65 |
| `gemma_4_31b` | ❌ | — | — | — | 10,218 ms | 29,616 ms | $0 (free tier) |
| `gemma_4_26b_a4b` | ❌ | — | — | — | 10,883 ms | 42,444 ms | $0 (free tier) |

_See [METHODOLOGY.md](../../METHODOLOGY.md) for scoring rules and [LIMITATIONS.md](../../LIMITATIONS.md) for caveats._
