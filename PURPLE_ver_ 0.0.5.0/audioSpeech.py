import os
import hashlib
import winsound
import numpy as np
import scipy.io.wavfile as wav

REFERENCE_VOICE = r"F:\Music\Voices\saturoGojo_compilation_ver2.mp3"
CACHE_DIR = "tts_cache"
os.makedirs(CACHE_DIR, exist_ok=True)

_model = None
_gpt_latent = None
_speaker_emb = None


def _load_model():
    global _model, _gpt_latent, _speaker_emb
    if _model is not None:
        return
    import torch
    from TTS.api import TTS

    device = "cuda" if torch.cuda.is_available() else "cpu"
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
    _model = tts.synthesizer.tts_model
    _gpt_latent, _speaker_emb = _model.get_conditioning_latents(
        audio_path=[REFERENCE_VOICE]
    )


def _path_for(text):
    key = REFERENCE_VOICE + "|" + text
    name = hashlib.md5(key.encode("utf-8")).hexdigest() + ".wav"
    return os.path.join(CACHE_DIR, name)


def generate(text):
    path = _path_for(text)
    if not os.path.exists(path):
        _load_model()
        out = _model.inference(
            text=text,
            language="en",
            gpt_cond_latent=_gpt_latent,
            speaker_embedding=_speaker_emb,
        )
        audio = (np.array(out["wav"]) * 32767).astype(np.int16)
        wav.write(path, 24000, audio)
    return path


def speak(text):
    print(text)
    winsound.PlaySound(generate(text), winsound.SND_FILENAME)