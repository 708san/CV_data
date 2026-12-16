"""SDXL/Tiny-SDの画像生成を簡単に使うAPI。

モデルはload()を呼んだときだけ取得し、学習済みLoRAは固定revisionとSHA-256を検証する。
"""
from __future__ import annotations

import hashlib
from importlib import metadata
from pathlib import Path
import re
from typing import Any

from ._image_utils import oriented_rgb

from . import loras
from ._torch_utils import choose_torch_device, cuda_device_aliases, normalize_torch_device, torch_device_available


class GenerationError(RuntimeError):
    """画像生成の準備・実行に失敗した場合。"""


_SDXL_ID = "stabilityai/stable-diffusion-xl-base-1.0"
_SDXL_REVISION = "cae78213d9dd74e36e0eb4c99ca83b4aeb94fb1a"
_TINY_SD_ID = "segmind/tiny-sd"
_TINY_SD_REVISION = "252ce164b33431e42db66b366f82dc15e4df7575"
_DEFAULT_LORA = object()


def available_devices(*, model: str = "auto") -> dict[str, bool]:
    """利用可能なCPU・CUDA GPU・Apple MPSを確認する。

    CPUはTiny-SDの実行先として利用できます。``model="sdxl"``を指定した
    場合だけ、SDXLのCPU非対応を反映してCPUをFalseにします。
    """
    if model not in {"auto", "sdxl", "tiny-sd"}:
        raise ValueError("modelは'auto'、'sdxl'または'tiny-sd'です。")
    try:
        import torch
    except ImportError as exc:
        raise GenerationError("画像生成にはtorchが必要です。pip install 'cv-data-lesson[diffusion]'を実行してください。") from exc
    mps = getattr(getattr(torch.backends, "mps", None), "is_available", lambda: False)()
    cuda_available = bool(torch.cuda.is_available())
    cpu_available = model != "sdxl"
    return {"cpu": cpu_available, **cuda_device_aliases(torch.cuda.device_count(), cuda_available), "mps": bool(mps)}


class ImageGenerator:
    """読み込み済み画像生成モデル。"""

    def __init__(self, pipeline: Any, task: str, device: str, torch_module: Any,
                 trigger_words: tuple[str, ...] = (), *, lora_loaded: bool = False,
                 model: str = "sdxl") -> None:
        self._pipeline = pipeline
        self.task = task
        self.device = device
        self._torch = torch_module
        self.trigger_words = trigger_words
        self._lora_loaded = lora_loaded
        self.model = model

    def generate(
        self,
        prompt: str,
        *,
        image: Any = None,
        strength: float = 0.65,
        negative_prompt: str | None = None,
        num_inference_steps: int = 25,
        guidance_scale: float = 7.0,
        seed: int | None = None,
        width: int | None = None,
        height: int | None = None,
        use_trigger: bool = True,
        lora_scale: float = 1.0,
    ) -> Any:
        """文章から画像を作るか、元画像を文章に沿って描き変える。

        image-to-imageのstrengthは0に近いほど元画像を保ち、1に近いほど大きく変える。
        戻り値はPillowのImage。画像生成には正確な文字描画は期待できない。
        """
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("promptには空でない説明文を指定してください。")
        if self.task == "image-to-image":
            if self.model == "tiny-sd":
                raise ValueError("Tiny-SDはtext-to-imageのみ対応しています。image-to-imageにはSDXLを指定してください。")
            if image is None:
                raise ValueError("image-to-imageでは変換元のimageが必要です。")
            if not 0.0 <= strength <= 1.0:
                raise ValueError("strengthは0から1の間で指定してください。")
            image = _open_rgb_image(image)
        elif image is not None:
            raise ValueError("imageを使う場合はtask='image-to-image'でモデルを読み込んでください。")
        if not isinstance(num_inference_steps, int) or num_inference_steps < 1:
            raise ValueError("num_inference_stepsは1以上の整数にしてください。")
        if guidance_scale < 0:
            raise ValueError("guidance_scaleは0以上にしてください。")
        if isinstance(lora_scale, bool) or not isinstance(lora_scale, (int, float)) or not 0.0 <= lora_scale <= 1.0:
            raise ValueError("lora_scaleは0.0から1.0の数値で指定してください。")
        if not self._lora_loaded and lora_scale != 1.0:
            raise ValueError("lora_scaleを変更するには、generation.load()でLoRAを指定してください。")

        full_prompt = prompt.strip()
        if use_trigger:
            for trigger in self.trigger_words:
                if trigger.casefold() not in full_prompt.casefold():
                    full_prompt = f"{trigger}, {full_prompt}"

        kwargs: dict[str, Any] = {
            "prompt": full_prompt,
            "num_inference_steps": num_inference_steps,
            "guidance_scale": guidance_scale,
        }
        if self.task == "image-to-image":
            kwargs.update(image=image, strength=strength)
        if negative_prompt is not None:
            kwargs["negative_prompt"] = negative_prompt
        if width is not None:
            kwargs["width"] = width
        if height is not None:
            kwargs["height"] = height
        if seed is not None:
            kwargs["generator"] = self._torch.Generator(device=self.device).manual_seed(seed)
        if self._lora_loaded:
            kwargs["cross_attention_kwargs"] = {"scale": float(lora_scale)}
        result = self._pipeline(**kwargs)
        return result.images[0]


def load(
    *,
    task: str = "text-to-image",
    lora: str | None | object = _DEFAULT_LORA,
    model: str = "auto",
    base_model: str | None = None,
    base_revision: str | None = None,
    device: str = "auto",
    cache_dir: str | Path | None = None,
    local_files_only: bool = False,
) -> ImageGenerator:
    """GPUではSDXL、CPUではTiny-SDを自動選択して読み込む。

    ``model="sdxl"``または``device="cuda"``のように明示した指定は厳密に
    扱い、利用できない環境で別モデルへ黙って切り替えません。Tiny-SDは
    LoRAとimage-to-imageに対応しないため、LoRAを指定すると明示的に拒否します。
    モデルの重みはcheckoutやPyPIに含めず、Hugging Faceのキャッシュへ取得する。
    """
    if task not in {"text-to-image", "image-to-image"}:
        raise ValueError("taskは'text-to-image'または'image-to-image'です。")
    if model not in {"auto", "sdxl", "tiny-sd"}:
        raise ValueError("modelは'auto'、'sdxl'または'tiny-sd'です。")
    if base_revision is not None and not isinstance(base_revision, str):
        raise ValueError("base_revisionには完全な40桁のGit commit SHAを指定してください。")
    if base_revision is not None and not re.fullmatch(r"[0-9a-fA-F]{40}", base_revision):
        raise ValueError("base_revisionには完全な40桁のGit commit SHAを指定してください。")
    try:
        device = normalize_torch_device(device, allow_auto=True)
    except ValueError as exc:
        raise ValueError("deviceは'auto'、'cpu'、'cuda'（cuda:0も入力可）など、または'mps'から選んでください。") from exc

    # Reject combinations that can never work before importing the optional
    # stack or touching the Hugging Face cache. This avoids downloading a
    # multi-gigabyte pipeline for an incompatible request.
    anticipated_model = "tiny-sd" if model == "auto" and device == "cpu" else model
    if anticipated_model == "tiny-sd" and task == "image-to-image":
        raise ValueError("Tiny-SDはtext-to-imageのみ対応しています。image-to-imageにはmodel='sdxl'を指定してください。")
    if anticipated_model == "sdxl" and device == "cpu":
        raise GenerationError(
            "SDXLはCPU実行をサポート対象にしていません。model='tiny-sd'またはmodel='auto'を指定してください。"
        )
    if anticipated_model == "tiny-sd" and lora is not _DEFAULT_LORA and lora is not None:
        raise ValueError("Tiny-SDはLoRAに対応していません。lora=Noneを指定してください。")
    if anticipated_model == "tiny-sd" and (base_model is not None or base_revision is not None):
        raise ValueError("Tiny-SDではbase_modelとbase_revisionを指定できません。")
    try:
        import torch
    except ImportError as exc:
        raise GenerationError("画像生成にはdiffusion追加依存が必要です。pip install 'cv-data-lesson[diffusion]'を実行してください。") from exc

    devices = available_devices()
    requested_device = device
    if device == "auto":
        device, _used_cpu_fallback = choose_torch_device(
            device,
            {key: value for key, value in devices.items() if key in {"cpu", "cuda", "mps"}},
        )
    if model == "auto":
        model = "tiny-sd" if device == "cpu" else "sdxl"
    if requested_device != "auto" and not torch_device_available(device, devices):
        raise GenerationError(f"device={device!r}はこの環境で利用できません。available_devices()で確認してください。")
    if lora is _DEFAULT_LORA:
        lora = "fluent_emoji_3d" if model == "sdxl" else None
    if model == "tiny-sd" and task == "image-to-image":
        raise ValueError("Tiny-SDはtext-to-imageのみ対応しています。image-to-imageにはmodel='sdxl'を指定してください。")
    if model == "sdxl" and device == "cpu":
        raise GenerationError(
            "SDXLはCPU実行をサポート対象にしていません。model='tiny-sd'またはmodel='auto'を指定してください。"
        )
    if model == "tiny-sd" and lora is not None:
        raise ValueError("Tiny-SDはLoRAに対応していません。lora=Noneを指定してください。")
    if model == "tiny-sd" and (base_model is not None or base_revision is not None):
        raise ValueError("Tiny-SDではbase_modelとbase_revisionを指定できません。")
    if requested_device == "auto" and device == "cpu":
        import warnings
        warnings.warn(
            "GPUが利用できないため、画像生成をTiny-SDのCPU実行へ切り替えます。"
            "GPUを必須にする場合はdevice='cuda'を明示してください（cuda:0も入力できます）。",
            RuntimeWarning,
            stacklevel=2,
        )
    try:
        from diffusers import AutoPipelineForImage2Image, AutoPipelineForText2Image, DiffusionPipeline
    except ImportError as exc:
        raise GenerationError("画像生成にはdiffusion追加依存が必要です。pip install 'cv-data-lesson[diffusion]'を実行してください。") from exc
    if model == "tiny-sd":
        adapter = None
    else:
        adapter = loras.get_model(lora) if lora is not None else None
    if model == "tiny-sd":
        base_model = _TINY_SD_ID
        base_revision = _TINY_SD_REVISION
    if adapter is None:
        if model == "sdxl" and not base_model:
            base_model = _SDXL_ID
            base_revision = base_revision or _SDXL_REVISION
        elif not base_revision:
            if base_model:
                raise ValueError("独自のbase_modelには固定したbase_revisionも指定してください。")
    else:
        if base_model is not None and base_model != adapter.base_model:
            raise ValueError("このLoRAはSDXL 1.0用です。別の基盤モデルではlora=Noneを指定してください。")
        if base_revision is not None and base_revision != adapter.base_revision:
            raise ValueError("登録LoRAとの互換性を保つため、基盤モデルrevisionは登録値から変更できません。")
        base_model = adapter.base_model
        base_revision = adapter.base_revision

    if adapter is not None:
        _check_lora_dependencies()

    dtype = torch.float16 if device == "cuda" or device.startswith("cuda:") else torch.float32
    pipeline_class = AutoPipelineForImage2Image if task == "image-to-image" else AutoPipelineForText2Image
    load_kwargs: dict[str, Any] = {
        "revision": base_revision,
        "torch_dtype": dtype,
        "use_safetensors": True,
        "local_files_only": local_files_only,
    }
    if cache_dir is not None:
        load_kwargs["cache_dir"] = str(cache_dir)
    try:
        if model == "tiny-sd":
            pipeline = DiffusionPipeline.from_pretrained(base_model, **load_kwargs)
        else:
            pipeline = pipeline_class.from_pretrained(base_model, **load_kwargs)
        pipeline.to(device)
        if adapter is not None:
            from huggingface_hub import hf_hub_download

            adapter_path = Path(hf_hub_download(
                repo_id=adapter.repository,
                filename=adapter.filename,
                revision=adapter.revision,
                cache_dir=str(cache_dir) if cache_dir is not None else None,
                local_files_only=local_files_only,
            ))
            actual_sha256 = _sha256(adapter_path)
            if actual_sha256 != adapter.sha256:
                raise GenerationError(
                    f"LoRAのSHA-256が一致しません。取得を中断しました: {actual_sha256}"
                )
            pipeline.load_lora_weights(str(adapter_path), adapter_name=adapter.id)
    except GenerationError:
        raise
    except Exception as exc:
        raise GenerationError(f"画像生成モデルを読み込めませんでした: {exc}") from exc
    triggers = adapter.trigger_words if adapter is not None else ()
    return ImageGenerator(
        pipeline, task, device, torch, triggers,
        lora_loaded=adapter is not None,
        model=model,
    )


def _check_lora_dependencies() -> None:
    """Fail before model downloads for known LoRA dependency problems."""
    try:
        metadata.version("peft")
    except metadata.PackageNotFoundError as exc:
        raise GenerationError(
            "LoRAにはPEFTが必要です。画像生成用のcv-data-lesson[diffusion]を"
            "新しい環境に導入してください。LoRAなしならlora=Noneを選べます。"
        ) from exc
    try:
        installed = metadata.version("torchao")
    except metadata.PackageNotFoundError:
        return  # Normal SDXL weights are not torchao-quantized.
    match = re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?", installed)
    if match and tuple(int(part or 0) for part in match.groups()) < (0, 16, 0):
        raise GenerationError(
            f"torchao {installed} は登録LoRAのPEFT連携で既知の互換性問題があります。"
            "画像生成専用の新しいランタイムで、PyTorchに合うtorchao/PEFTの組み合わせを"
            "確認してください。LoRAなしならlora=Noneを明示してください。"
        )


def _open_rgb_image(image: Any) -> Any:
    try:
        from PIL import Image
    except ImportError as exc:
        raise GenerationError("画像の読み込みにはPillowが必要です。pip install 'cv-data-lesson[diffusion]'を実行してください。") from exc
    if isinstance(image, (str, Path)):
        with Image.open(image) as opened:
            return oriented_rgb(opened)
    if isinstance(image, Image.Image):
        return oriented_rgb(image)
    raise TypeError("imageには画像ファイルのパスまたはPillow Imageを指定してください。")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


__all__ = ["GenerationError", "ImageGenerator", "available_devices", "load"]
