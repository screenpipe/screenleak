# ScreenLeak — https://github.com/screenpipe/screenleak
# SPDX-License-Identifier: Apache-2.0
"""Tests for the ScreenGuard-VLM-4B-v3 image adapter."""

from __future__ import annotations

import importlib.util
import json
import sys
import types
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent
ADAPTER_PATH = ROOT / "image" / "src" / "adapters" / "screenguard_vlm.py"


def _load_adapter_module() -> types.ModuleType:
    spec = importlib.util.spec_from_file_location("screenleak_screenguard_vlm", ADAPTER_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def adapter() -> types.ModuleType:
    return _load_adapter_module()


def test_parse_boxes_normalized_1000_and_canonical_labels(adapter: types.ModuleType) -> None:
    raw = json.dumps(
        {
            "policy_profile": "desktop_privacy",
            "boxes": [
                {
                    "bbox_2d": [100, 200, 300, 250],
                    "label": "API_KEY",
                    "placeholder": "[[API_KEY#1]]",
                    "confidence": 0.92,
                },
                {
                    "bbox_2d": [500, 400, 750, 450],
                    "label": "PII_NAME",
                    "placeholder": "[[PII_NAME#1]]",
                    "confidence": 1.4,
                },
                {
                    "bbox_2d": [10, 10, 10, 50],
                    "label": "EMAIL",
                    "confidence": 0.8,
                },
            ],
        }
    )
    boxes = adapter._parse_boxes_to_screenleak(raw, orig_w=2000, orig_h=1000)
    assert boxes == [
        {"bbox": [200, 200, 400, 50], "label": "secret", "text": "", "score": 0.92},
        {"bbox": [1000, 400, 500, 50], "label": "private_person", "text": "", "score": 1.0},
    ]


def test_parse_boxes_fenced_and_malformed(adapter: types.ModuleType) -> None:
    fenced = (
        "```json\n"
        + json.dumps(
            {
                "boxes": [
                    {"box_2d": [0.1, 0.2, 0.5, 0.4], "label": "EMAIL", "confidence": "bad"},
                    {"bbox": [1100, 100, 1500, 200], "label": "PRIVATE_REPO", "confidence": -0.2},
                ]
            }
        )
        + "\n```"
    )
    boxes = adapter._parse_boxes_to_screenleak(fenced, orig_w=1600, orig_h=1000)
    assert boxes == [
        {"bbox": [160, 200, 640, 200], "label": "private_email", "text": "", "score": 1.0},
        {"bbox": [1100, 100, 400, 100], "label": "private_repo", "text": "", "score": 0.0},
    ]
    assert adapter._parse_boxes_to_screenleak("not json", 1000, 1000) == []


def test_redact_via_mocked_openai_server(
    adapter: types.ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pil_image = pytest.importorskip("PIL.Image")
    img_path = tmp_path / "screen.png"
    pil_image.new("RGB", (2000, 1000), color=(240, 240, 240)).save(img_path)

    captured: dict[str, Any] = {}

    class _FakeResponse:
        def __init__(self, payload: dict[str, Any]) -> None:
            self._body = json.dumps(payload).encode("utf-8")

        def read(self) -> bytes:
            return self._body

        def __enter__(self) -> Any:
            return self

        def __exit__(self, *args: object) -> None:
            return None

    class _FakeOpener:
        def open(self, req: Any, timeout: float = 60.0) -> _FakeResponse:
            captured["url"] = req.full_url
            captured["payload"] = json.loads(req.data.decode("utf-8"))
            content = json.dumps(
                {
                    "policy_profile": "desktop_privacy",
                    "boxes": [
                        {
                            "bbox_2d": [250, 500, 500, 600],
                            "label": "EMAIL",
                            "placeholder": "[[EMAIL#1]]",
                            "confidence": 0.99,
                        }
                    ],
                }
            )
            return _FakeResponse({"choices": [{"message": {"content": content}}]})

    monkeypatch.setenv("SCREENGUARD_BASE_URL", "http://127.0.0.1:8080/v1/")
    monkeypatch.setenv("SCREENGUARD_MAX_EDGE", "1000")
    monkeypatch.setattr(adapter.urllib.request, "build_opener", lambda *a, **kw: _FakeOpener())

    adapter.setup()
    spans = adapter.redact(str(img_path))

    assert captured["url"] == "http://127.0.0.1:8080/v1/chat/completions"
    img_url = captured["payload"]["messages"][1]["content"][0]["image_url"]["url"]
    sent_img = pil_image.open(BytesIO(adapter.base64.b64decode(img_url.split(",", 1)[1])))
    assert sent_img.size == (1000, 500)
    assert spans == [
        {"bbox": [500, 500, 500, 100], "label": "private_email", "text": "", "score": 0.99}
    ]


def _install_fake_hf_stack(
    monkeypatch: pytest.MonkeyPatch,
    *,
    file_exists_result: bool,
    hub_adapter_cfg: dict[str, Any] | None,
    include_peft: bool,
    tmp_path: Path,
) -> dict[str, Any]:
    calls: dict[str, Any] = {"auto_model": [], "auto_processor": [], "peft": []}

    fake_torch = types.ModuleType("torch")
    fake_torch.float32 = "float32"
    fake_torch.float16 = "float16"
    fake_torch.bfloat16 = "bfloat16"
    fake_torch.cuda = types.SimpleNamespace(
        is_available=lambda: False,
        is_bf16_supported=lambda: False,
    )

    class _FakeModel:
        def __init__(self, tag: str) -> None:
            self.tag = tag

        def to(self, device: str) -> _FakeModel:
            return self

        def eval(self) -> _FakeModel:
            return self

    class _FakeAutoModel:
        @classmethod
        def from_pretrained(cls, model_id: str, **kwargs: Any) -> _FakeModel:
            calls["auto_model"].append((model_id, kwargs))
            return _FakeModel(f"base:{model_id}")

    class _FakeAutoProcessor:
        @classmethod
        def from_pretrained(cls, model_id: str) -> str:
            calls["auto_processor"].append(model_id)
            return f"processor:{model_id}"

    fake_transformers = types.ModuleType("transformers")
    fake_transformers.AutoModelForImageTextToText = _FakeAutoModel
    fake_transformers.AutoProcessor = _FakeAutoProcessor

    fake_hf_hub = types.ModuleType("huggingface_hub")
    fake_hf_hub.file_exists = lambda repo_id, filename: file_exists_result

    def _hf_hub_download(repo_id: str, filename: str) -> str:
        cfg_file = tmp_path / "adapter_config.json"
        cfg_file.write_text(json.dumps(hub_adapter_cfg or {}), encoding="utf-8")
        return str(cfg_file)

    fake_hf_hub.hf_hub_download = _hf_hub_download

    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "transformers", fake_transformers)
    monkeypatch.setitem(sys.modules, "huggingface_hub", fake_hf_hub)

    if include_peft:
        class _FakePeftModel:
            @classmethod
            def from_pretrained(cls, base_model: _FakeModel, adapter_id: str) -> _FakeModel:
                calls["peft"].append((base_model.tag, adapter_id))
                return _FakeModel(f"peft:{base_model.tag}+{adapter_id}")

        fake_peft = types.ModuleType("peft")
        fake_peft.PeftModel = _FakePeftModel
        monkeypatch.setitem(sys.modules, "peft", fake_peft)
    else:
        monkeypatch.setitem(sys.modules, "peft", None)

    return calls


def test_get_hf_model_dispatches_peft_and_full_checkpoints(
    adapter: types.ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = _install_fake_hf_stack(
        monkeypatch,
        file_exists_result=True,
        hub_adapter_cfg={
            "base_model_name_or_path": "unsloth/Qwen3-VL-4B-Instruct-unsloth-bnb-4bit"
        },
        include_peft=True,
        tmp_path=tmp_path,
    )
    monkeypatch.delenv("SCREENGUARD_BASE_MODEL", raising=False)
    monkeypatch.delenv("SCREENGUARD_DEVICE", raising=False)
    monkeypatch.setattr(adapter, "_has_module", lambda _name: False)

    model, proc = adapter._get_hf_model("jagrit/ScreenGuard-VLM-4B-v3")
    assert proc == "processor:jagrit/ScreenGuard-VLM-4B-v3"
    assert model.tag == "peft:base:Qwen/Qwen3-VL-4B-Instruct+jagrit/ScreenGuard-VLM-4B-v3"
    assert calls["peft"] == [("base:Qwen/Qwen3-VL-4B-Instruct", "jagrit/ScreenGuard-VLM-4B-v3")]

    merged_dir = tmp_path / "merged_ckpt"
    merged_dir.mkdir()
    merged_model, _ = adapter._get_hf_model(str(merged_dir))
    assert merged_model.tag == f"base:{merged_dir}"
    assert len(calls["peft"]) == 1


def test_get_hf_model_missing_peft_raises_clear_error(
    adapter: types.ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = _install_fake_hf_stack(
        monkeypatch,
        file_exists_result=True,
        hub_adapter_cfg={"base_model_name_or_path": "Qwen/Qwen3-VL-4B-Instruct"},
        include_peft=False,
        tmp_path=tmp_path,
    )
    with pytest.raises(
        ImportError,
        match=(
            "Install peft to load LoRA adapters directly, or serve "
            "jagrit/ScreenGuard-VLM-4B-v3-GGUF via llama-server and set SCREENGUARD_BASE_URL"
        ),
    ):
        adapter._get_hf_model("jagrit/ScreenGuard-VLM-4B-v3")
    assert calls["auto_model"] == []


def test_screenguard_vlm_registered_in_unified_leaderboard_metadata() -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_unified_leaderboard as bul

    assert "screenguard_vlm" in bul.LOCAL
    assert "screenguard_vlm" in bul.ADAPTER_MODELS
