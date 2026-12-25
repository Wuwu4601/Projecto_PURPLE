"Custom voice generation for PURPLE."

import os
import hashlib
import winsound
import numpy as np
import scipy.io.wavfile as wav
import re
import textwrap

from concurrent.futures import ThreadPoolExecutor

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

def split_text(text):
    "Cut the answer into sentences that XTTS can handle."
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        yield from textwrap.wrap(sentence, 240)


def speak(text):

    print(text)

    # Si la frase completa ya esta en cache, se reproduce tal cual
    whole = _path_for(text)
    if os.path.exists(whole):
        winsound.PlaySound(whole, winsound.SND_FILENAME)
        return

    # Un hilo genera la siguiente parte mientras suena la actual
    with ThreadPoolExecutor(max_workers=1) as pool:
        for path in pool.map(generate, split_text(text)):
            winsound.PlaySound(path, winsound.SND_FILENAME)
