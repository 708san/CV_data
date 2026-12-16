"""Lightweight classroom setup and API context; no model or data downloads."""
from __future__ import annotations

import inspect
import json
import re
from importlib import metadata
from urllib.parse import urlsplit

from . import datasets, display, generation, models, ocr, vision

_REPO = "https://github.com/708san/CV_data.git"
_PROFILES = {
    "ocr": ("文字認識", "ocr,display", "ocr", "japanese_receipts_detailed"),
    "detection": ("物体検出", "vision,display", "torch", "bangladeshi_ewaste_image"),
    "segmentation": ("領域分割", "vision,display", "torch", "fruitseg30"),
    "generation": ("画像生成", "diffusion,display", "torch", None),
    "classification": ("画像分類", "torch,display", "torch", "tomato_leaves"),
    "regression": ("数値予測", "torch,display", "torch", "lefood_set"),
}


def profile(method: str) -> dict:
    """Return a fresh classroom profile, not a claim of runtime compatibility."""
    if method not in _PROFILES:
        raise ValueError(f"技術は{', '.join(_PROFILES)}から選んでください。")
    name, extra, family, sample = _PROFILES[method]
    return {"method": method, "name": name, "extras": extra,
            "runtime_family": family, "sample_id": sample}


def install_packages(method: str, *, version: str, commit: str | None = None) -> list[str]:
    """Build exact pip arguments for the classroom profile; never run pip."""
    chosen = profile(method)
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+(?:\.dev\d+)?", version):
        raise ValueError("公開版番号を指定してください。")
    if commit is not None and (not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit)):
        raise ValueError("候補版には40桁の固定コミットSHAを指定してください。")
    package = f"cv-data-lesson[{chosen['extras']}]"
    package += f"=={version}" if commit is None else f" @ git+{_REPO}@{commit}"
    # The CPU package in the previously QC'd classroom recipe. The library
    # does not auto-install PaddlePaddle or guarantee arbitrary platforms.
    return (["paddlepaddle==3.2.0"] if method == "ocr" else []) + [package]


def verify_install(*, version: str, commit: str | None = None) -> dict:
    """Check installed distribution provenance, including VCS commit for candidates."""
    if commit is not None and (not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit)):
        raise ValueError("候補版には40桁の固定コミットSHAを指定してください。")
    dist = metadata.distribution("cv-data-lesson")
    identity = {"version": dist.version, "commit": None, "source": "index-or-unknown"}
    raw = dist.read_text("direct_url.json")
    if raw is not None:
        direct = json.loads(raw)
        info = direct.get("vcs_info", {})
        identity.update(source=direct.get("url"), commit=info.get("commit_id"))
    if dist.version != version:
        raise RuntimeError(f"教材指定版 {version} と導入版 {dist.version} が一致しません。新しいランタイムで準備し直してください。")
    if commit is None and raw is not None:
        raise RuntimeError("公開版の確認に開発版・直接URL由来の導入物は使用できません。")
    if commit is not None:
        url = urlsplit(identity["source"] or "")
        if (url.scheme != "https" or url.netloc != "github.com" or
                url.path.rstrip("/") not in ("/708san/CV_data.git", "/708san/CV_data") or
                identity["commit"] != commit):
            raise RuntimeError("候補版の取得元またはコミットが一致しません。新しいランタイムで準備し直してください。")
    return identity


def prompt_context(method: str) -> str:
    """Generate a short API contract from actual signatures, without loading models."""
    chosen = profile(method)
    common = {"datasets.get": datasets.get, "display.render": display.render}
    api = {
        "ocr": {"ocr.load": ocr.load, "OCR.predict": ocr.OCR.predict},
        "detection": {"vision.load_detector": vision.load_detector, "ObjectDetector.predict": vision.ObjectDetector.predict},
        "segmentation": {"vision.load_segmenter": vision.load_segmenter, "PromptSegmenter.predict": vision.PromptSegmenter.predict},
        "generation": {"generation.load": generation.load, "ImageGenerator.generate": generation.ImageGenerator.generate},
        "classification": {"models.ResNetClassifier": models.ResNetClassifier, "ResNetClassifier.fit": models.ResNetClassifier.fit, "ResNetClassifier.predict": models.ResNetClassifier.predict},
        "regression": {"models.ResNetRegressor": models.ResNetRegressor, "ResNetRegressor.fit": models.ResNetRegressor.fit, "ResNetRegressor.predict": models.ResNetRegressor.predict},
    }[method]
    notes = {
        "ocr": "OCRResult.textは全文、linesは文字・信頼度・polygon。CPUを指定する。",
        "detection": "Detectionのリスト。label,score,box。COCOの80種類のみ。",
        "segmentation": "点またはboxの一方を指定。物の名前は返さない。",
        "generation": "授業初回はgeneration.load(lora=None)。Tiny-SDはCPU、文章から画像のみ。画像生成の指示は英語を基本とする。",
        "classification": "学習画像と評価画像を分ける。登録データの列・分割を実際に確認する。",
        "regression": "学習画像と評価画像を分ける。画像1枚またはペア、目標値の単位と列を確認する。",
    }
    lines = [f"技術: {chosen['name']}", f"追加機能: {chosen['extras']}", notes[method],
             "画像入力はパス/Pillow Image。座標はEXIF補正後。以下は実装から取得したAPI:"]
    for name, fn in (common | api).items():
        sig = inspect.signature(fn)
        # Default LoRA is an internal sentinel, not a valid Python expression.
        if name == "generation.load":
            param = sig.parameters["lora"].replace(default=None)
            sig = sig.replace(parameters=[param if p.name == "lora" else p for p in sig.parameters.values()])
            lines.append("generation.loadのlora=None表記は授業推奨値（元の既定値とは異なる）。")
        lines.append(f"{name}{sig}")
    return "\n".join(lines)
