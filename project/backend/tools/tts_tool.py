import base64
import io
import os
from typing import Optional, Tuple

import soundfile as sf

# 尝试本地 CosyVoice2；若未安装则返回清晰错误并可由前端展示。
COSYVOICE_MODEL_DIR = os.getenv("COSYVOICE_MODEL_DIR", "model/CosyVoice2")

_cosyvoice = None


def _load_cosyvoice():
    global _cosyvoice
    if _cosyvoice is not None:
        return _cosyvoice
    try:
        from cosyvoice import CosyVoice2  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            "CosyVoice2 未安装或导入失败，请确保已 pip install cosyvoice 且模型已放在 model/CosyVoice2。"
        ) from exc

    try:
        _cosyvoice = CosyVoice2(COSYVOICE_MODEL_DIR)
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"加载 CosyVoice2 模型失败，检查目录是否存在：{COSYVOICE_MODEL_DIR}"
        ) from exc
    return _cosyvoice


def _wav_to_base64(audio, sr: int) -> Tuple[Optional[dict], Optional[str]]:
    try:
        buf = io.BytesIO()
        sf.write(buf, audio, sr, format="WAV")
        audio_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        return {"audio_base64": audio_b64, "mime": "audio/wav"}, None
    except Exception as exc:  # noqa: BLE001
        return None, f"ERROR: 音频编码失败：{exc}"


def text_to_speech(text: str):
    """
    使用本地 CosyVoice2 模型将文本转语音。
    返回 (payload, error)，payload 包含 base64 音频和 mime。
    """
    if not text.strip():
        return None, "WARN: 文本为空，跳过语音合成。"

    try:
        cosy = _load_cosyvoice()
    except Exception as exc:  # noqa: BLE001
        return None, f"ERROR: {exc}"

    try:
        # CosyVoice2 接口：inference(text=..., stream=False) -> (audio, sr) / dict
        out = cosy.inference(text=text, stream=False)
    except Exception as exc:  # noqa: BLE001
        return None, f"ERROR: CosyVoice2 推理失败：{exc}"

    # 兼容不同返回类型
    audio = None
    sr = 24000
    if isinstance(out, tuple) and len(out) >= 2:
        audio, sr = out[0], out[1]
    elif isinstance(out, dict):
        audio = out.get("tts_speech") or out.get("wav") or out.get("audio")
        sr = out.get("sample_rate") or sr

    if audio is None:
        return None, "ERROR: CosyVoice2 未返回音频。"

    return _wav_to_base64(audio, sr)
