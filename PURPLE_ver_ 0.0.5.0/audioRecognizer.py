import speech_recognition as sr
from audioSpeech import speak


def listen_once():
    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 0.6
    speak("So, what are we doing today? Make it fun.")
    with sr.Microphone() as microphone:
        recognizer.adjust_for_ambient_noise(microphone, duration=0.3)
        try:
            audio = recognizer.listen(microphone, timeout=5, phrase_time_limit=6)
        except sr.WaitTimeoutError:
            speak("I didn't hear a thing. Don't be shy.")
            return ""
    try:
        return recognizer.recognize_google(audio, language="es-ES").lower()
    except sr.UnknownValueError:
        speak("Hm? I couldn't understand that. Say it again, will ya?")
    except sr.RequestError:
        speak("The voice service isn't responding. Even I can't fix that.")
    return ""