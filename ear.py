"Only for hearing the user. English, 100% local."

import re

import numpy as np
import speech_recognition as sr
from faster_whisper import WhisperModel

from voice import speak

_whisper = WhisperModel("small.en", device="cpu", compute_type="int8")
_recognizer = sr.Recognizer()
_recognizer.pause_threshold = 0.8
_microphone = sr.Microphone()

with _microphone as source:
    _recognizer.adjust_for_ambient_noise(source, duration=1)


def listen_once(prompt=None):
    "Wait until something is actually said and return it in lowercase."

    if prompt:
        speak(prompt)

    while True:

        with _microphone as source:
            audio = _recognizer.listen(source, phrase_time_limit=10)

        raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768

        segments, _ = _whisper.transcribe(
            samples,
            language="en",
            vad_filter=True,
            condition_on_previous_text=False,
            initial_prompt="Purple, what time is it? Open Spotify. Open Visual Studio Code. Remember that.",
        )

        text = " ".join(s.text for s in segments).lower()
        text = " ".join(re.sub(r"[^\w\s']", " ", text).split())

        # Silence and noise are ignored without complaining
        if text:
            return text
