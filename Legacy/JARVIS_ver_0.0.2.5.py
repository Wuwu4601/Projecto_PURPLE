import speech_recognition as sr

recognizer = sr.Recognizer()

with sr.Microphone() as microphone:
    print("Que quieres hacer hoy?")
    audio = recognizer.listen(microphone)
    
goal = recognizer.recognize_google(audio, language="es-ES")

if goal == "nada":
    print("ok")
    
else: print(f"Entrando en proceso para {goal}")
