import base64
import io
import os
from typing import Optional, Tuple

import numpy as np
import soundfile as sf

# MeloTTS 本地模型路径
MELOTTS_MODEL_DIR = os.getenv("MELOTTS_MODEL_DIR", "models/MeloTTS")

_melotts = None


def _load_melotts():
    global _melotts
    if _melotts is not None:
        return _melotts
    try:
        from melo.api import TTS  # type: ignore
    except ImportError as exc:  # noqa: BLE001
        raise RuntimeError(
            "MeloTTS 未安装，请运行: pip install git+https://github.com/myshell-ai/MeloTTS.git"
        ) from exc
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"MeloTTS 导入失败: {exc}\n提示: 请运行 'pip install git+https://github.com/myshell-ai/MeloTTS.git'"
        ) from exc

    try:
        # 使用中文语言，CPU 设备
        # 如果模型在本地，MeloTTS 会自动检测
        device = 'cpu'
        _melotts = TTS(language='ZH', device=device)
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"初始化 MeloTTS 失败: {exc}\n"
            f"提示: 确保已安装 MeloTTS 且模型文件在 {MELOTTS_MODEL_DIR}"
        ) from exc
    return _melotts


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
    使用本地 MeloTTS 模型将文本转语音（仅支持中文）。
    返回 (payload, error)，payload 包含 base64 音频和 mime。
    """
    if not text.strip():
        return None, "WARN: 文本为空，跳过语音合成。"

    try:
        model = _load_melotts()
    except RuntimeError as exc:  # noqa: BLE001
        error_msg = str(exc)
        if "未安装" in error_msg or "MeloTTS" in error_msg:
            return None, f"ERROR: {error_msg}"
        return None, f"ERROR: {error_msg}"
    except Exception as exc:  # noqa: BLE001
        return None, f"ERROR: MeloTTS 加载失败 - {exc}"

    try:
        # MeloTTS 中文接口
        # 获取中文说话人 ID
        speaker_ids = model.hps.data.spk2id
        speaker_id = speaker_ids.get('ZH', 1)  # 默认使用 ZH 说话人
        
        speed = 1.0
        
        # 尝试直接调用 tts 方法获取音频数据
        # MeloTTS 的 tts 方法可能返回 (audio_array, sample_rate) 或直接返回 audio_array
        try:
            result = model.tts(text, speaker_id, speed=speed)
            if isinstance(result, tuple) and len(result) == 2:
                audio, sr = result
            else:
                # 如果只返回音频，使用默认采样率
                audio = result
                sr = model.hps.data.sampling_rate if hasattr(model.hps.data, 'sampling_rate') else 44100
        except (AttributeError, TypeError):
            # 如果 tts 方法不存在或参数不对，使用 tts_to_file 然后读取
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                tmp_path = tmp_file.name
            try:
                model.tts_to_file(text, speaker_id, tmp_path, speed=speed)
                audio, sr = sf.read(tmp_path)
            finally:
                # 清理临时文件
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
        
        # 确保 audio 是 numpy 数组
        if not isinstance(audio, np.ndarray):
            audio = np.array(audio, dtype=np.float32)
        
        # 确保采样率是整数
        sr = int(sr)
        
    except Exception as exc:  # noqa: BLE001
        return None, f"ERROR: MeloTTS 推理失败：{exc}"

    if audio is None or len(audio) == 0:
        return None, "ERROR: MeloTTS 未返回音频。"

    return _wav_to_base64(audio, sr)
