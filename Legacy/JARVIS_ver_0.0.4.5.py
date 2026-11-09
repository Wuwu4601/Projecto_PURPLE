import speech_recognition as sr
import pyttsx3
import os

engine = pyttsx3.init()
voice = engine.getProperty('voices')

engine.setProperty('voice', voice[1].id)


print("")
print("==            ==  =====  ==     =====  =====  ===  ===  =====      ")
print("  ==   ==   ==    ====   ==     ==     =   =  == == ==  ====       ")
print("    ==    ==      =====  =====  =====  =====  ==    ==  =====      ")
print("")
print("         ===  ===     ======      ==          ==  ==    ==         ")
print("         == == ==     == ==         ==  ==  ==    ==    ==         ")
print("         ==    ==  =  ==  ==          ==  ==        ====           ")
print("")  

recognizer = sr.Recognizer()

def speak(text):
    engine = pyttsx3.init()
    engine.setProperty('voice', voice[1].id)
    engine.say(text)
    engine.runAndWait()
    
speak("prueba 1")
speak("prueba 2")
speak("prueba 3")

def listen():
    with sr.Microphone() as microphone:
        speak("What do you wanna do today?")
        print("What do you wanna do today?")
        audio = recognizer.listen(microphone)

    try:
        text = recognizer.recognize_google(audio, language="es-ES")
        return text
        
    except sr.UnknownValueError:
        speak("I didn't understand.")
        print("I didn't understand.")
        return ""
    
speak("Welcome Mr. Wu")



while True:
    
    g = listen()
    
    speak(f"Did you say... {g}")
    print("Did you say...", g)
    
    if g.lower() == "nada":
        speak("OK")
        print("OK")
        break

    
    elif ("browser" in g.lower()) or ("abre browser" in g.lower()) or ("abre el navegador" in g.lower()):
        print("Openning... Zen")
        speak("Openning... Zen")
        os.system(r'"C:\Program Files\Zen Browser\Zen.exe"')
    
    elif ("spotify" in g.lower()) or ("abre spotify" in g.lower()):
        print("Openning... Spotify")
        speak("Openning... Spotify")
        os.system(r'"C:\Users\montr\AppData\Roaming\Spotify\Spotify.exe"')
    
    elif ("discord" in g.lower()) or ("abre discord" in g.lower()):
        print("Openning... Discord")
        speak("Openning... Discord")
        os.system(r'"C:\Users\montr\AppData\Local\Discord\app-1.0.9256\Discord.exe"')
    
    elif ("vscode" in g.lower()) or ("abre vscode" in g.lower()) or ("bscode" in g.lower()) or("abre bscode" in g.lower()) or ("abre visual studio code" in g.lower()):
       print("Openning... Visual Studio Code")
       speak("Openning... Visual Studio Code")
       os.system(r'"C:\Users\montr\AppData\Local\Programs\Microsoft VS Code\Code.exe"')
       
    