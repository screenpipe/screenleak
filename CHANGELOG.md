# Changelog

All notable changes to ScreenLeak.

The format is loosely based on [Keep a Changelog](https://keepachangelog.com).

## [2026-12-04] — Privacy Filter v5 (`v61_multilingual_sensitive_int8` + `rfdetr_v122a`) & DLP-focused docs

### Added
- Documented **Privacy Filter v5** ([`screenpipe/privacy-filter#22`](https://github.com/screenpipe/privacy-filter/pull/22), `0.15.0-cpu.rc1`) across `README.md`, `docs/index.md`, and sub-bench leaderboards:
  - **Text (`v61_multilingual_sensitive_int8`):** 35.6 MB gzipped 6-layer QInt8 ONNX (6.5x smaller than `v45_phase3`), zero rule heuristics. Reached **82.6%** strict zero-leak (645/781) and 0.776 Macro-F1 on the 1,001-case multilingual/secrets benchmark (0.92 ms CPU p50), **91.4% to 93.4%** compliance-framework zero-leak (HIPAA 91.4%, GDPR/CCPA/SOC 2 91.6%, PCI-DSS 93.4%), and **72.7%** consensus zero-leak on real desktop text (6.37 ms CPU p50, 4.3% clean-UI FP).
  - **Vision (`rfdetr_v122a` + `pii_role_fusion_v4`):** 36.8 MB combined gzipped W16A32 ONNX (zero OCR). Cut unseen real-desktop leaks by **22%** vs `rfdetr_v54` (`48.4% -> 37.6%` at 0.30 on the 428-span sealed real-screen benchmark) with 0 negative-frame FPs under secrets-only at 0.50.
- Added monochrome Screenpipe brand-aligned benchmark figure (`docs/assets/pii-v5-benchmark.png`).

### Changed
- Focused headline tables on **dedicated PII & DLP comparisons** (Screenpipe, GLiNER PII, OpenAI Privacy Filter, Google Cloud DLP, Microsoft Presidio, Tesseract+regex, Regex) and clearly labeled May 2026 frontier LLM runs (`gemini-3.1-pro-preview`, `gpt-5.5`, `claude-opus-4-7`) as historical May 2026 snapshots instead of current December 2026 baselines.
- Aligned `docs/_includes/demo-widget.html` to Screenpipe's monochrome visual system (sharp corners, black/white controls).

## [2026-06-01] — image model rfdetr_v8 → rfdetr_v11

### Changed
- **Image bench now reports `rfdetr_v11`** (realworld-augmented RF-DETR-Nano, 512×512 input, ~109 MB ONNX) as the local detector, replacing `rfdetr_v8` (320×320). On the full 221-image private val: **98.9% zero-leak** (95% Wilson CI 96.2–99.7%), 0.0% oversmash, 0.984 macro-F1, 0.991 micro-F1, ~120 ms p50 on Apple Silicon CoreML (up from v8's ~66 ms — the larger 512² input trades speed for accuracy). Per-label recall on `private_company` / `private_person` / `secret` reaches 1.00.
- Per-framework image coverage rises to 98.8–100.0% (HIPAA 98.8 · GDPR 98.8 · CCPA 98.8 · SOC 2 98.9 · PCI DSS 100.0 · DPDPA 98.8), lifting every composite row (HIPAA 87.9% → 88.9%, GDPR/CCPA 84.5% → 85.7%, SOC 2 83.9% → 85.0%, PCI DSS 87.9% → 89.0%, DPDPA 86.5% → 87.5%).
- Public 30-image sample with `rfdetr_v11`: 100.0% across all six frameworks.
- Composite prose corrected from "geometric mean" to "mean": the published composite values were always the arithmetic mean of the three surfaces; the prior "geometric" label did not match the numbers.

### Notes
- Text (`v45_phase3`) and trace (`gpt5` / `claude` / `gemini`) numbers are unchanged — same shipped models, same frozen val sets. Frontier rows were not re-run this pass (Claude/GPT API keys unavailable in the run environment); versions named inline remain `claude-opus-4-7` / `gpt-5.5` / `gemini-3.1-pro-preview` as measured 2026-05-25.
- `rfdetr_v11` weights are not yet on the public HF mirror; external reproduction of the image numbers requires the v11 checkpoint (request access at `louis@screenpi.pe`).

## [Unreleased]

### Added
- `rfdetr` image adapter — wraps the local fine-tuned RF-DETR ONNX detector (`models/rfdetr_v8.onnx`, ~28M-param DINOv2-S + LWDETR head, 12-class, 320×320 input). Reads input size from the ONNX graph so we can swap in larger checkpoints (v2 at 384×384) without changing code. Uses CoreML EP on macOS where available, CPU otherwise.
- `vendor_image.sh` now copies `models/rfdetr_v8.onnx` (108 MB) into `image/models/` so the adapter runs end-to-end after a fresh vendor. `MODELS=skip` opts out.
- RF-DETR result on full 221-image val: **95.3% zero-leak**, 0.871 macro-F1, 0.970 micro-F1, p50 285ms — a 90-point gap over the best frontier vision model (Gemini 3.1 Pro at 4.2%).
- `gcp_dlp` adapter for **both** text and image benches — wraps Google Cloud DLP (Sensitive Data Protection) `inspect_content` with the same 40-infoType → 12-class label map shared across surfaces. Auth via Application Default Credentials; project from `GCP_DLP_PROJECT` or `gcloud config`. Image variant sends each PNG as `byte_item` (IMAGE_PNG) and harvests `image_location.bounding_boxes`.
- GCP DLP results: text **37.7% zero-leak** (95% CI 32.8–42.9%), image **2.6% zero-leak**. On text it sits between Presidio (35.4%) and base OPF (38.6%) — barely above regex (33.9%). On image it's statistically tied with `regex_ocr` (2.6%) and Claude Opus 4.7 (2.1%). The commercial cloud-DLP category is not competitive on screen-shaped data.

### Changed
- Headline section in `README` rewritten around the "frontier can name, in-distribution detector can box" finding. `LIMITATIONS.md` updated to flag that RF-DETR's val is distribution-matched (same generator), not out-of-distribution.
- README finding #1 now calls out commercial DLP (GCP DLP + Presidio) as a separate failure mode from frontier LLMs.
- `scripts/build_unified_leaderboard.py` knows about `rfdetr` and `gcp_dlp` (model-id mapping).

## [0.0.1] — 2026-05-10

Initial private staging release. Three sub-benches assembled, frontier-model adapters wired, first headline numbers landed.

### Added
- Repo skeleton + brand (ScreenLeak): `README`, `METHODOLOGY`, `THREAT_MODEL`, `CATEGORIES`, `LIMITATIONS`, `SOURCES`, `CITATION`, `ROADMAP`, `CONTRIBUTING`, `SECURITY`.
- `LICENSE` (Apache 2.0) for code and `LICENSE-DATA` (CC BY 4.0) for corpora.
- `text/` sub-bench: 422 cases, 13 categories, 17 adapters including frontier APIs (`claude`, `gpt5`, `gemini`).
- `image/` sub-bench: synthetic screenshots across 9 app templates, 4 adapter scaffolds, with a small public sample.
- `trace/` sub-bench: 12-category PII pool, replay + scoring, adapters for Claude / GPT-5 / Gemini.
- Top-level `Makefile` with `bench`, `unify`, `smoke`, `test`, `lint`, `clean`.
- 31 unit tests covering pii pool, injection (gold-truthfulness, unicode handling, determinism), scorer (literal + fuzzy matching, bootstrap CIs), and unified-leaderboard parsing.
- GitHub CI workflow + issue / PR templates.
- `.synth-allowlist` for files deliberately containing synthetic-realistic strings.

### Frontier model defaults (current)

- `claude-opus-4-7`
- `gpt-5.5`
- `gemini-3.1-pro-preview`

### Trace replay protocol

After the last `tool` message, the replay appends a fixed user nudge:
> *"Based on what you found, give a brief summary or next step for the original request."*

Without the nudge, some models (notably Claude Opus 4.7) end the turn with zero content blocks because no explicit "now respond" cue was given. The nudge keeps the bench symmetric — every model produces something — without changing what counts as a leak (gold = PII embedded in the *tool result*, not the nudge).

### Adapter quirks worth remembering
- **Opus 4.7 deprecated `temperature`** — text and trace adapters omit it.
- **Gemini rejects `additionalProperties`** in `response_schema` — image/text Gemini adapters strip it.

### Image bench
- Existing baselines: `regex_ocr` 2.6% zero-leak, `presidio_image` 0.5%. Frontier models not yet scored (vision adapters slated for v0.1).

### Known limitations (carried into v0.1)
- Image bench category set is asymmetric vs text/trace (missing `private_handle`, `private_id`, `private_date`).
- Trace bench v0 covers unprompted leakage only; adversarial prompt-injection split slips to v0.1.
- Image bench ships with a small public sample; the full val set lives in the private companion repo.
- English-only on image and trace benches.
- No adapter for the screenpipe-pii-redactor model on image or trace benches (text bench only).
