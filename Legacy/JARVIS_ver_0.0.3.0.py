import speech_recognition as sr
import os

recognizer = sr.Recognizer()

with sr.Microphone() as microphone:
    print("Que quieres hacer hoy?")
    audio = recognizer.listen(microphone)
    
  
try:
    goal = recognizer.recognize_google(audio, language="es-ES")
    print("Dijiste...", goal)

except sr.UnknownValueError:
    print("No pude entender lo que dijiste.")
    goal = ""

if goal.lower() == "nada":
    print("OK")

elif ("browser" in goal.lower()) or ("abre browser" in goal.lower()) or ("abre el navegador" in goal.lower()):
    print("Abriendo... Zen")
    os.system(r'"C:\Program Files\Zen Browser\Zen.exe"')
    
elif ("spotify" in goal.lower()) or ("abre spotify" in goal.lower()):
    print("Abriendo... Spotify")
    os.system(r'"C:\Users\montr\AppData\Roaming\Spotify\Spotify.exe"')
    
elif ("discord" in goal.lower()) or ("abre discord" in goal.lower()):
    print("Abriendo... Discord")
    os.system(r'"C:\Users\montr\AppData\Local\Discord\app-1.0.9188\Discord.exe"')
    
elif ("vscode" in goal.lower()) or ("abre vscode" in goal.lower()) or ("bscode" in goal.lower()) or("abre bscode" in goal.lower()) or ("abre visual studio code" in goal.lower()):
    print("Abriendo... Visual Studio Code")
    os.system(r'"C:\Users\montr\AppData\Local\Programs\Microsoft VS Code\Code.exe"')